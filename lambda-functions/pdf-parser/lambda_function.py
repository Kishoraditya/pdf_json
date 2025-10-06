import json
import boto3
import pdfplumber
import fitz
from io import BytesIO
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    AWS Lambda handler for PDF text extraction.
    
    Expected event structure:
    {
        "bucket": "s3-bucket-name",
        "key": "path/to/document.pdf"
    }
    """
    try:
        # Get S3 object details from event
        bucket = event['bucket']
        key = event['key']
        
        logger.info(f"Processing PDF: s3://{bucket}/{key}")
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        logger.info(f"Downloaded PDF, size: {len(pdf_content)} bytes")
        
        # Extract text using pdfplumber
        text_data = extract_text_pdfplumber(pdf_content)
        
        # Extract metadata using PyMuPDF
        metadata = extract_metadata_pymupdf(pdf_content)
        
        # Calculate overall confidence
        overall_confidence = calculate_overall_confidence(text_data)
        
        result = {
            'text': text_data['text'],
            'confidence': overall_confidence,
            'layout': text_data['layout'],
            'metadata': metadata,
            'processor': 'pdf-text-extractor',
            'processing_info': {
                'pages_processed': len(text_data['text']),
                'total_characters': sum(len(page['text']) for page in text_data['text']),
                'extraction_method': 'pdfplumber'
            }
        }
        
        logger.info(f"Successfully processed {len(text_data['text'])} pages")
        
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
        error_msg = f"Error processing PDF: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': error_msg})
        }


def extract_text_pdfplumber(pdf_content):
    """Extract text and layout information using pdfplumber"""
    text_blocks = []
    layout_info = []
    
    try:
        with pdfplumber.open(BytesIO(pdf_content)) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                
                if page_text:
                    # Calculate confidence based on text characteristics
                    confidence = calculate_text_confidence(page_text, page)
                    
                    text_blocks.append({
                        'page': page_num + 1,
                        'text': page_text,
                        'confidence': confidence,
                        'word_count': len(page_text.split()),
                        'char_count': len(page_text)
                    })
                    
                    # Extract layout information
                    chars = page.chars
                    words = page.extract_words()
                    
                    layout_info.append({
                        'page': page_num + 1,
                        'char_count': len(chars),
                        'word_count': len(words),
                        'bbox': page.bbox,
                        'width': page.width,
                        'height': page.height
                    })
                else:
                    # Empty page
                    text_blocks.append({
                        'page': page_num + 1,
                        'text': '',
                        'confidence': 0.0,
                        'word_count': 0,
                        'char_count': 0
                    })
                    
                    layout_info.append({
                        'page': page_num + 1,
                        'char_count': 0,
                        'word_count': 0,
                        'bbox': page.bbox,
                        'width': page.width,
                        'height': page.height
                    })
    
    except Exception as e:
        logger.error(f"Error in pdfplumber extraction: {str(e)}")
        raise
    
    return {
        'text': text_blocks,
        'layout': layout_info
    }


def extract_metadata_pymupdf(pdf_content):
    """Extract PDF metadata using PyMuPDF"""
    try:
        doc = fitz.open(stream=pdf_content, filetype="pdf")
        metadata = doc.metadata
        
        # Get additional document information
        page_count = doc.page_count
        is_encrypted = doc.is_encrypted
        
        # Check if PDF is searchable (has text layer)
        has_text = False
        for page_num in range(min(3, page_count)):  # Check first 3 pages
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                has_text = True
                break
        
        doc.close()
        
        return {
            'title': metadata.get('title', ''),
            'author': metadata.get('author', ''),
            'creator': metadata.get('creator', ''),
            'producer': metadata.get('producer', ''),
            'subject': metadata.get('subject', ''),
            'keywords': metadata.get('keywords', ''),
            'creation_date': metadata.get('creationDate', ''),
            'modification_date': metadata.get('modDate', ''),
            'pages': page_count,
            'encrypted': is_encrypted,
            'has_text_layer': has_text
        }
    
    except Exception as e:
        logger.error(f"Error in metadata extraction: {str(e)}")
        return {
            'pages': 0,
            'encrypted': False,
            'has_text_layer': False,
            'error': str(e)
        }


def calculate_text_confidence(text, page):
    """Calculate confidence score for extracted text"""
    if not text or not text.strip():
        return 0.0
    
    # Base confidence for born-digital PDFs is high
    base_confidence = 0.95
    
    # Adjust based on text characteristics
    word_count = len(text.split())
    char_count = len(text)
    
    # Penalize very short extractions
    if word_count < 5:
        base_confidence *= 0.7
    elif word_count < 20:
        base_confidence *= 0.85
    
    # Check for garbled text (high ratio of non-alphanumeric characters)
    alphanumeric_chars = sum(1 for c in text if c.isalnum())
    if char_count > 0:
        alphanumeric_ratio = alphanumeric_chars / char_count
        if alphanumeric_ratio < 0.5:
            base_confidence *= 0.6
    
    return min(1.0, max(0.1, base_confidence))


def calculate_overall_confidence(text_data):
    """Calculate overall confidence across all pages"""
    if not text_data['text']:
        return 0.0
    
    page_confidences = [page['confidence'] for page in text_data['text']]
    
    # Weight by page content (pages with more text get higher weight)
    weights = []
    for page in text_data['text']:
        weight = max(1, page['word_count'] / 10)  # Minimum weight of 1
        weights.append(weight)
    
    if sum(weights) == 0:
        return 0.0
    
    # Calculate weighted average
    weighted_confidence = sum(conf * weight for conf, weight in zip(page_confidences, weights))
    total_weight = sum(weights)
    
    return weighted_confidence / total_weight
