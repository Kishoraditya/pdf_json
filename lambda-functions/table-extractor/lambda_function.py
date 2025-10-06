import json
import boto3
import camelot
import pandas as pd
from io import BytesIO
import tempfile
import os
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    AWS Lambda handler for table extraction from PDFs.
    
    Expected event structure:
    {
        "bucket": "s3-bucket-name",
        "key": "path/to/document.pdf",
        "options": {
            "flavor": "lattice",
            "pages": "all",
            "table_areas": null,
            "columns": null
        }
    }
    """
    try:
        # Get S3 object details from event
        bucket = event['bucket']
        key = event['key']
        options = event.get('options', {})
        
        # Table extraction configuration
        flavor = options.get('flavor', 'lattice')  # 'lattice' or 'stream'
        pages = options.get('pages', 'all')
        table_areas = options.get('table_areas')  # List of table areas
        columns = options.get('columns')  # Column separators for stream flavor
        
        logger.info(f"Processing PDF for table extraction: s3://{bucket}/{key}")
        logger.info(f"Extraction options: flavor={flavor}, pages={pages}")
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        logger.info(f"Downloaded PDF, size: {len(pdf_content)} bytes")
        
        # Extract tables
        table_results = extract_tables(pdf_content, flavor, pages, table_areas, columns)
        
        result = {
            'tables': table_results['tables'],
            'confidence': table_results['confidence'],
            'format': 'json',
            'coordinates': table_results['coordinates'],
            'processor': 'table-extractor',
            'processing_info': {
                'tables_found': len(table_results['tables']),
                'extraction_method': flavor,
                'pages_processed': table_results['pages_processed']
            }
        }
        
        logger.info(f"Successfully extracted {len(table_results['tables'])} tables")
        
        return {
            'statusCode': 200,
            'body': json.dumps(result, default=str)  # Handle datetime serialization
        }
        
    except KeyError as e:
        error_msg = f"Missing required parameter: {str(e)}"
        logger.error(error_msg)
        return {
            'statusCode': 400,
            'body': json.dumps({'error': error_msg})
        }
    except Exception as e:
        error_msg = f"Error extracting tables: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': error_msg})
        }


def extract_tables(pdf_content, flavor='lattice', pages='all', table_areas=None, columns=None):
    """Extract tables from PDF using Camelot"""
    # Save PDF to temporary file (Camelot requires file path)
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        tmp_file.write(pdf_content)
        tmp_file_path = tmp_file.name
    
    try:
        logger.info(f"Extracting tables using {flavor} flavor")
        
        # Prepare Camelot parameters
        camelot_kwargs = {
            'pages': pages,
            'flavor': flavor
        }
        
        # Add flavor-specific parameters
        if flavor == 'lattice':
            if table_areas:
                camelot_kwargs['table_areas'] = table_areas
        elif flavor == 'stream':
            if columns:
                camelot_kwargs['columns'] = columns
        
        # Extract tables using Camelot
        tables = camelot.read_pdf(tmp_file_path, **camelot_kwargs)
        
        logger.info(f"Camelot found {len(tables)} tables")
        
        extracted_tables = []
        total_confidence = 0
        pages_processed = set()
        
        for i, table in enumerate(tables):
            logger.info(f"Processing table {i + 1}/{len(tables)}")
            
            # Convert table to structured format
            table_data = process_table_data(table)
            
            # Calculate confidence based on table properties
            confidence = calculate_table_confidence(table)
            total_confidence += confidence
            
            # Track processed pages
            pages_processed.add(table.page)
            
            extracted_tables.append({
                'table_id': i + 1,
                'page': table.page,
                'data': table_data['data'],
                'headers': table_data['headers'],
                'shape': table.shape,
                'confidence': confidence,
                'bbox': table._bbox,
                'accuracy': table.accuracy,
                'whitespace': table.whitespace,
                'metadata': {
                    'parsing_report': table.parsing_report,
                    'flavor': flavor,
                    'extraction_method': 'camelot'
                }
            })
        
        # Calculate overall confidence
        avg_confidence = total_confidence / len(tables) if tables else 0
        
        return {
            'tables': extracted_tables,
            'confidence': avg_confidence,
            'coordinates': [table['bbox'] for table in extracted_tables],
            'pages_processed': len(pages_processed)
        }
    
    except Exception as e:
        logger.error(f"Error in table extraction: {str(e)}")
        raise
    
    finally:
        # Clean up temporary file
        try:
            os.unlink(tmp_file_path)
        except Exception as e:
            logger.warning(f"Failed to clean up temp file: {str(e)}")


def process_table_data(table):
    """Process and clean table data"""
    try:
        # Get the DataFrame
        df = table.df
        
        # Clean the data
        df_cleaned = clean_table_dataframe(df)
        
        # Extract headers (first row if it looks like headers)
        headers = []
        data_rows = []
        
        if len(df_cleaned) > 0:
            # Check if first row looks like headers
            first_row = df_cleaned.iloc[0].tolist()
            if is_header_row(first_row, df_cleaned):
                headers = first_row
                data_rows = df_cleaned.iloc[1:].to_dict('records')
            else:
                # Use column indices as headers
                headers = [f"Column_{i+1}" for i in range(len(df_cleaned.columns))]
                data_rows = df_cleaned.to_dict('records')
        
        return {
            'headers': headers,
            'data': data_rows
        }
    
    except Exception as e:
        logger.error(f"Error processing table data: {str(e)}")
        return {
            'headers': [],
            'data': []
        }


def clean_table_dataframe(df):
    """Clean and normalize table DataFrame"""
    try:
        # Make a copy to avoid modifying original
        df_clean = df.copy()
        
        # Remove completely empty rows and columns
        df_clean = df_clean.dropna(how='all')  # Remove empty rows
        df_clean = df_clean.loc[:, df_clean.notna().any()]  # Remove empty columns
        
        # Strip whitespace from string columns
        for col in df_clean.columns:
            if df_clean[col].dtype == 'object':
                df_clean[col] = df_clean[col].astype(str).str.strip()
        
        # Replace empty strings with None
        df_clean = df_clean.replace('', None)
        
        return df_clean
    
    except Exception as e:
        logger.error(f"Error cleaning DataFrame: {str(e)}")
        return df


def is_header_row(row, df):
    """Determine if a row looks like a header row"""
    try:
        # Simple heuristics to identify header rows
        if not row or all(pd.isna(cell) or cell == '' for cell in row):
            return False
        
        # Check if row contains mostly text (not numbers)
        text_count = 0
        for cell in row:
            if cell and isinstance(cell, str):
                # Check if cell contains mostly alphabetic characters
                if any(char.isalpha() for char in str(cell)):
                    text_count += 1
        
        # If most cells contain text, likely a header
        return text_count >= len(row) * 0.6
    
    except Exception as e:
        logger.error(f"Error checking header row: {str(e)}")
        return False


def calculate_table_confidence(table):
    """Calculate confidence score for extracted table"""
    try:
        # Get Camelot's built-in metrics
        accuracy = table.accuracy
        whitespace = table.whitespace
        
        # Base confidence from accuracy
        base_confidence = accuracy / 100.0
        
        # Adjust based on whitespace (less whitespace is generally better)
        whitespace_penalty = whitespace / 100.0
        confidence = base_confidence * (1 - whitespace_penalty * 0.3)
        
        # Adjust based on table size (very small tables might be false positives)
        rows, cols = table.shape
        if rows < 2 or cols < 2:
            confidence *= 0.5
        elif rows < 3:
            confidence *= 0.7
        
        # Ensure confidence is within valid range
        confidence = max(0.1, min(1.0, confidence))
        
        logger.info(f"Table confidence: {confidence:.2f} (accuracy: {accuracy}, whitespace: {whitespace})")
        
        return confidence
    
    except Exception as e:
        logger.error(f"Error calculating table confidence: {str(e)}")
        return 0.5  # Default moderate confidence
