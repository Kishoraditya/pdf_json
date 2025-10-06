import json
import boto3
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io
import logging
import tempfile
import os

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Configure Tesseract path for Lambda environment
if os.environ.get('AWS_LAMBDA_FUNCTION_NAME'):
    pytesseract.pytesseract.tesseract_cmd = '/opt/bin/tesseract'


def lambda_handler(event, context):
    """
    AWS Lambda handler for OCR processing.
    
    Expected event structure:
    {
        "bucket": "s3-bucket-name",
        "key": "path/to/document.pdf",
        "options": {
            "language": "eng",
            "dpi": 300,
            "quality_threshold": 30
        }
    }
    """
    try:
        # Get S3 object details from event
        bucket = event['bucket']
        key = event['key']
        options = event.get('options', {})
        
        # OCR configuration
        language = options.get('language', 'eng')
        dpi = options.get('dpi', 300)
        quality_threshold = options.get('quality_threshold', 30)
        
        logger.info(f"Processing PDF for OCR: s3://{bucket}/{key}")
        logger.info(f"OCR options: language={language}, dpi={dpi}, threshold={quality_threshold}")
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        logger.info(f"Downloaded PDF, size: {len(pdf_content)} bytes")
        
        # Convert PDF to images and apply OCR
        ocr_results = process_ocr(pdf_content, language, dpi, quality_threshold)
        
        result = {
            'text': ocr_results['text'],
            'confidence': ocr_results['confidence'],
            'language': ocr_results['language'],
            'quality_score': ocr_results['quality_score'],
            'processor': 'ocr-processor',
            'processing_info': {
                'pages_processed': len(ocr_results['text']),
                'total_characters': sum(len(page['text']) for page in ocr_results['text']),
                'extraction_method': 'tesseract',
                'dpi': dpi,
                'language': language
            }
        }
        
        logger.info(f"Successfully processed {len(ocr_results['text'])} pages with OCR")
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
        
    except KeyError as e:
        error_msg = f"Missing required parameter: {str(e)}"
        logger.error(error_msg)
        return {
            'statusCode': 400,
            'body': json.dumps({'error': error_msg})
        }
    except Exception as e:
        error_msg = f"Error processing PDF with OCR: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': error_msg})
        }


def process_ocr(pdf_content, language='eng', dpi=300, quality_threshold=30):
    """Process PDF with OCR using Tesseract"""
    try:
        # Convert PDF to images
        logger.info("Converting PDF to images...")
        images = convert_from_bytes(pdf_content, dpi=dpi, fmt='PNG')
        logger.info(f"Converted to {len(images)} images")
        
        ocr_results = []
        total_confidence = 0
        quality_scores = []
        
        for page_num, image in enumerate(images):
            logger.info(f"Processing page {page_num + 1}/{len(images)}")
            
            # Preprocess image for better OCR
            processed_image = preprocess_image(image)
            
            # Calculate image quality score
            quality_score = calculate_image_quality(processed_image)
            quality_scores.append(quality_score)
            
            # Apply OCR with confidence data
            try:
                ocr_data = pytesseract.image_to_data(
                    processed_image, 
                    output_type=pytesseract.Output.DICT,
                    lang=language,
                    config='--psm 1'  # Automatic page segmentation with OSD
                )
                
                # Extract text and confidence
                page_result = extract_text_from_ocr_data(ocr_data, quality_threshold)
                
                ocr_results.append({
                    'page': page_num + 1,
                    'text': page_result['text'],
                    'confidence': page_result['confidence'],
                    'word_count': page_result['word_count'],
                    'quality_score': quality_score,
                    'bbox_count': page_result['bbox_count']
                })
                
                total_confidence += page_result['confidence']
                
            except Exception as e:
                logger.error(f"OCR failed for page {page_num + 1}: {str(e)}")
                ocr_results.append({
                    'page': page_num + 1,
                    'text': '',
                    'confidence': 0.0,
                    'word_count': 0,
                    'quality_score': quality_score,
                    'error': str(e)
                })
        
        # Calculate overall metrics
        avg_confidence = total_confidence / len(images) if images else 0
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        return {
            'text': ocr_results,
            'confidence': avg_confidence,
            'language': language,
            'quality_score': avg_quality
        }
    
    except Exception as e:
        logger.error(f"Error in OCR processing: {str(e)}")
        raise


def preprocess_image(image):
    """Preprocess image to improve OCR accuracy"""
    try:
        # Convert to grayscale if not already
        if image.mode != 'L':
            image = image.convert('L')
        
        # Apply basic image enhancements
        # Note: More sophisticated preprocessing could be added here
        # such as deskewing, noise removal, contrast enhancement
        
        return image
    
    except Exception as e:
        logger.error(f"Error in image preprocessing: {str(e)}")
        return image


def extract_text_from_ocr_data(ocr_data, quality_threshold):
    """Extract text from Tesseract OCR data with confidence filtering"""
    page_text = []
    page_confidences = []
    bbox_count = 0
    
    for i, word in enumerate(ocr_data['text']):
        if word.strip():
            confidence = int(ocr_data['conf'][i])
            
            # Filter words below quality threshold
            if confidence > quality_threshold:
                page_text.append(word)
                page_confidences.append(confidence)
                bbox_count += 1
    
    # Join text and calculate average confidence
    text = ' '.join(page_text)
    avg_confidence = sum(page_confidences) / len(page_confidences) if page_confidences else 0
    
    return {
        'text': text,
        'confidence': avg_confidence / 100.0,  # Convert to 0-1 scale
        'word_count': len(page_text),
        'bbox_count': bbox_count
    }


def calculate_image_quality(image):
    """Calculate a simple quality score for the image"""
    try:
        width, height = image.size
        
        # Convert to grayscale for analysis if needed
        if image.mode != 'L':
            gray_image = image.convert('L')
        else:
            gray_image = image
        
        # Calculate basic quality metrics
        pixel_count = width * height
        
        # Resolution-based quality score
        if pixel_count > 2000000:  # > 2MP
            resolution_score = 0.9
        elif pixel_count > 1000000:  # > 1MP
            resolution_score = 0.7
        elif pixel_count > 500000:  # > 0.5MP
            resolution_score = 0.5
        else:
            resolution_score = 0.3
        
        # Aspect ratio check (prefer standard document ratios)
        aspect_ratio = width / height
        if 0.7 <= aspect_ratio <= 1.5:  # Reasonable document aspect ratio
            aspect_score = 1.0
        else:
            aspect_score = 0.8
        
        # Combine scores
        quality_score = (resolution_score * 0.7) + (aspect_score * 0.3)
        
        return min(1.0, max(0.1, quality_score))
    
    except Exception as e:
        logger.error(f"Error calculating image quality: {str(e)}")
        return 0.5  # Default moderate quality
