import os
import json
import boto3
import importlib.util
from django.conf import settings
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class ProcessorService:
    """
    Service to handle document processing.
    Runs Lambda functions locally in development, invokes them remotely in production.
    """
    
    def __init__(self):
        self.is_local = settings.DEBUG or os.getenv('RUN_LAMBDA_LOCAL', 'true').lower() == 'true'
        self.lambda_client = None if self.is_local else boto3.client('lambda')
    
    def process_pdf_text(self, bucket: str, key: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Extract text from PDF"""
        event = {
            'bucket': bucket,
            'key': key,
            'options': options or {}
        }
        
        if self.is_local:
            return self._run_local_function('pdf-parser', event)
        else:
            return self._invoke_lambda('pdf-text-extractor', event)
    
    def process_ocr(self, bucket: str, key: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process PDF with OCR"""
        event = {
            'bucket': bucket,
            'key': key,
            'options': options or {}
        }
        
        if self.is_local:
            return self._run_local_function('ocr-processor', event)
        else:
            return self._invoke_lambda('ocr-processor', event)
    
    def extract_tables(self, bucket: str, key: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Extract tables from PDF"""
        event = {
            'bucket': bucket,
            'key': key,
            'options': options or {}
        }
        
        if self.is_local:
            return self._run_local_function('table-extractor', event)
        else:
            return self._invoke_lambda('table-extractor', event)
    
    def _run_local_function(self, function_name: str, event: Dict[str, Any]) -> Dict[str, Any]:
        """Run Lambda function locally by importing and executing it"""
        try:
            # Path to the Lambda function
            function_path = os.path.join(
                settings.BASE_DIR.parent,
                'lambda-functions',
                function_name,
                'lambda_function.py'
            )
            
            if not os.path.exists(function_path):
                raise FileNotFoundError(f"Lambda function not found: {function_path}")
            
            # Import the Lambda function dynamically
            spec = importlib.util.spec_from_file_location("lambda_function", function_path)
            lambda_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(lambda_module)
            
            # Execute the Lambda handler
            logger.info(f"Running {function_name} locally with event: {event}")
            result = lambda_module.lambda_handler(event, {})
            
            # Parse the result (Lambda returns statusCode and body)
            if result.get('statusCode') == 200:
                return json.loads(result['body'])
            else:
                error_body = json.loads(result.get('body', '{}'))
                raise Exception(f"Lambda function failed: {error_body.get('error', 'Unknown error')}")
                
        except Exception as e:
            logger.error(f"Error running local function {function_name}: {str(e)}")
            raise
    
    def _invoke_lambda(self, function_name: str, event: Dict[str, Any]) -> Dict[str, Any]:
        """Invoke AWS Lambda function remotely"""
        try:
            logger.info(f"Invoking Lambda function: {function_name}")
            
            response = self.lambda_client.invoke(
                FunctionName=function_name,
                Payload=json.dumps(event)
            )
            
            result = json.loads(response['Payload'].read())
            
            if result.get('statusCode') == 200:
                return json.loads(result['body'])
            else:
                error_body = json.loads(result.get('body', '{}'))
                raise Exception(f"Lambda function failed: {error_body.get('error', 'Unknown error')}")
                
        except Exception as e:
            logger.error(f"Error invoking Lambda function {function_name}: {str(e)}")
            raise


# Global instance
processor_service = ProcessorService()
