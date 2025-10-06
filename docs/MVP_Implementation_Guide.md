# 🚀 MVP Implementation Guide: Step-by-Step Tutorial

## 📋 **Prerequisites Setup**

### **System Requirements**
```bash
# Check system requirements
python --version  # Should be 3.11+
docker --version  # Should be 20.0+
node --version    # Should be 18+
git --version     # Any recent version
```

### **AWS Account Setup**
```bash
# Install AWS CLI
pip install awscli

# Configure AWS credentials
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: us-west-2
# Default output format: json

# Verify AWS setup
aws sts get-caller-identity
```

## 🏗️ **Phase 1: Project Structure & Core Setup (Week 1)**

### **Step 1.1: Create Project Structure**
```bash
# Create main project directory
mkdir pdf-json-processor
cd pdf-json-processor

# Create directory structure
mkdir -p {backend,frontend,lambda-functions,infrastructure,docs,tests}
mkdir -p backend/{apps,config,requirements}
mkdir -p lambda-functions/{pdf-parser,ocr-processor,table-extractor,quality-validator}
mkdir -p infrastructure/{terraform,docker}
mkdir -p frontend/{src,public,components}

# Initialize git repository
git init
```

### **Step 1.2: Environment Configuration**
```bash
# Create environment files
cat > .env.example << 'EOF'
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/pdf_processor
REDIS_URL=redis://localhost:6379/0

# AWS Configuration
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_REGION=us-west-2
AWS_S3_BUCKET=pdf-processor-documents

# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Airflow Configuration
AIRFLOW_HOME=/opt/airflow
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql://airflow:airflow@postgres:5432/airflow

# Lambda Configuration
LAMBDA_RUNTIME=python3.11
LAMBDA_TIMEOUT=300
EOF

# Copy to actual environment file
cp .env.example .env
# Edit .env with your actual values
```

### **Step 1.3: Docker Setup**
```bash
# Create docker-compose.yml
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: pdf_processor
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  redis_data:
  minio_data:
EOF

# Start infrastructure services
docker-compose up -d postgres redis minio
```

### **Step 1.4: Django Backend Setup**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Create requirements.txt
cat > requirements/base.txt << 'EOF'
Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.1
psycopg2-binary==2.9.7
redis==5.0.1
celery==5.3.4
boto3==1.34.0
python-decouple==3.8
django-extensions==3.2.3
Pillow==10.1.0
pdfplumber==0.10.3
PyMuPDF==1.23.8
camelot-py[cv]==0.10.1
ocrmypdf==15.4.4
invoice2data==0.4.2
apache-airflow==2.7.3
EOF

# Install dependencies
pip install -r requirements/base.txt

# Create Django project
django-admin startproject config .
cd config
python manage.py startapp core
python manage.py startapp documents
python manage.py startapp workflows
python manage.py startapp tenants
```

### **Step 1.5: Django Configuration**
```python
# config/settings.py
import os
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
    'documents',
    'workflows',
    'tenants',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'tenants.middleware.TenantMiddleware',
]

ROOT_URLCONF = 'config.urls'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='pdf_processor'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default='password'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

# Redis Configuration
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': config('REDIS_URL'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# AWS Configuration
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_S3_BUCKET')
AWS_S3_REGION_NAME = config('AWS_REGION')

# Celery Configuration
CELERY_BROKER_URL = config('REDIS_URL')
CELERY_RESULT_BACKEND = config('REDIS_URL')
```

## 🔧 **Phase 2: Core Models & Database (Week 1-2)**

### **Step 2.1: Create Database Models**
```python
# tenants/models.py
from django.db import models
from django.contrib.auth.models import User

class Tenant(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    # Resource limits
    max_documents_per_month = models.IntegerField(default=1000)
    max_storage_gb = models.IntegerField(default=10)
    
    def __str__(self):
        return self.name

class TenantUser(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, default='user')
    created_at = models.DateTimeField(auto_now_add=True)
```

```python
# documents/models.py
from django.db import models
from tenants.models import Tenant

class Document(models.Model):
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    document_id = models.CharField(max_length=255, unique=True)
    original_filename = models.CharField(max_length=255)
    s3_key = models.CharField(max_length=500)
    document_type = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    confidence_score = models.FloatField(null=True, blank=True)
    extracted_data = models.JSONField(default=dict)
    processing_details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.document_id} - {self.original_filename}"
```

```python
# workflows/models.py
from django.db import models
from tenants.models import Tenant

class Workflow(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    configuration = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.tenant.name} - {self.name}"
```

### **Step 2.2: Run Migrations**
```bash
# Create and apply migrations
python manage.py makemigrations tenants
python manage.py makemigrations documents
python manage.py makemigrations workflows
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

## 📡 **Phase 3: Lambda Functions (Week 2-3)**

### **Step 3.1: PDF Text Extractor Lambda**
```bash
cd lambda-functions/pdf-parser

# Create requirements.txt
cat > requirements.txt << 'EOF'
pdfplumber==0.10.3
boto3==1.34.0
PyMuPDF==1.23.8
EOF

# Create lambda function
cat > lambda_function.py << 'EOF'
import json
import boto3
import pdfplumber
import fitz
from io import BytesIO

def lambda_handler(event, context):
    try:
        # Get S3 object details from event
        bucket = event['bucket']
        key = event['key']
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        # Extract text using pdfplumber
        text_data = extract_text_pdfplumber(pdf_content)
        
        # Extract metadata using PyMuPDF
        metadata = extract_metadata_pymupdf(pdf_content)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'text': text_data['text'],
                'confidence': text_data['confidence'],
                'layout': text_data['layout'],
                'metadata': metadata,
                'processor': 'pdf-text-extractor'
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def extract_text_pdfplumber(pdf_content):
    text_blocks = []
    layout_info = []
    
    with pdfplumber.open(BytesIO(pdf_content)) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_blocks.append({
                    'page': page_num + 1,
                    'text': page_text,
                    'confidence': 0.95  # High confidence for born-digital PDFs
                })
                
                # Extract layout information
                chars = page.chars
                layout_info.append({
                    'page': page_num + 1,
                    'char_count': len(chars),
                    'bbox': page.bbox
                })
    
    return {
        'text': text_blocks,
        'confidence': 0.95,
        'layout': layout_info
    }

def extract_metadata_pymupdf(pdf_content):
    doc = fitz.open(stream=pdf_content, filetype="pdf")
    metadata = doc.metadata
    
    return {
        'title': metadata.get('title', ''),
        'author': metadata.get('author', ''),
        'creator': metadata.get('creator', ''),
        'pages': doc.page_count,
        'encrypted': doc.is_encrypted
    }
EOF

# Create deployment package
zip -r pdf-parser.zip lambda_function.py
```

### **Step 3.2: OCR Processor Lambda**
```bash
cd ../ocr-processor

cat > requirements.txt << 'EOF'
boto3==1.34.0
Pillow==10.1.0
pytesseract==0.3.10
pdf2image==1.16.3
EOF

cat > lambda_function.py << 'EOF'
import json
import boto3
import pytesseract
from pdf2image import convert_from_bytes
from PIL import Image
import io

def lambda_handler(event, context):
    try:
        bucket = event['bucket']
        key = event['key']
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        # Convert PDF to images and apply OCR
        ocr_results = process_ocr(pdf_content)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'text': ocr_results['text'],
                'confidence': ocr_results['confidence'],
                'language': ocr_results['language'],
                'quality_score': ocr_results['quality_score'],
                'processor': 'ocr-processor'
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def process_ocr(pdf_content):
    # Convert PDF to images
    images = convert_from_bytes(pdf_content, dpi=300)
    
    ocr_results = []
    total_confidence = 0
    
    for page_num, image in enumerate(images):
        # Apply OCR with confidence data
        ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        
        page_text = []
        page_confidence = []
        
        for i, word in enumerate(ocr_data['text']):
            if word.strip():
                confidence = int(ocr_data['conf'][i])
                if confidence > 30:  # Filter low confidence words
                    page_text.append(word)
                    page_confidence.append(confidence)
        
        if page_text:
            avg_confidence = sum(page_confidence) / len(page_confidence)
            ocr_results.append({
                'page': page_num + 1,
                'text': ' '.join(page_text),
                'confidence': avg_confidence / 100
            })
            total_confidence += avg_confidence
    
    return {
        'text': ocr_results,
        'confidence': (total_confidence / len(images)) / 100 if images else 0,
        'language': 'eng',  # Default to English
        'quality_score': calculate_quality_score(images[0]) if images else 0
    }

def calculate_quality_score(image):
    # Simple quality assessment based on image properties
    width, height = image.size
    
    # Convert to grayscale for analysis
    gray_image = image.convert('L')
    
    # Calculate basic quality metrics
    pixel_count = width * height
    
    # Higher resolution generally means better quality
    if pixel_count > 2000000:  # > 2MP
        return 0.9
    elif pixel_count > 1000000:  # > 1MP
        return 0.7
    else:
        return 0.5
EOF

zip -r ocr-processor.zip lambda_function.py
```

### **Step 3.3: Table Extractor Lambda**
```bash
cd ../table-extractor

cat > requirements.txt << 'EOF'
camelot-py[cv]==0.10.1
boto3==1.34.0
pandas==2.1.3
EOF

cat > lambda_function.py << 'EOF'
import json
import boto3
import camelot
import pandas as pd
from io import BytesIO
import tempfile
import os

def lambda_handler(event, context):
    try:
        bucket = event['bucket']
        key = event['key']
        
        # Download PDF from S3
        s3 = boto3.client('s3')
        obj = s3.get_object(Bucket=bucket, Key=key)
        pdf_content = obj['Body'].read()
        
        # Extract tables
        table_results = extract_tables(pdf_content)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'tables': table_results['tables'],
                'confidence': table_results['confidence'],
                'format': table_results['format'],
                'coordinates': table_results['coordinates'],
                'processor': 'table-extractor'
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def extract_tables(pdf_content):
    # Save PDF to temporary file (Camelot requires file path)
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        tmp_file.write(pdf_content)
        tmp_file_path = tmp_file.name
    
    try:
        # Extract tables using Camelot
        tables = camelot.read_pdf(tmp_file_path, pages='all', flavor='lattice')
        
        extracted_tables = []
        total_confidence = 0
        
        for i, table in enumerate(tables):
            # Convert table to JSON format
            table_data = table.df.to_dict('records')
            
            # Calculate confidence based on table properties
            confidence = calculate_table_confidence(table)
            total_confidence += confidence
            
            extracted_tables.append({
                'table_id': i + 1,
                'page': table.page,
                'data': table_data,
                'shape': table.shape,
                'confidence': confidence,
                'bbox': table._bbox
            })
        
        avg_confidence = total_confidence / len(tables) if tables else 0
        
        return {
            'tables': extracted_tables,
            'confidence': avg_confidence,
            'format': 'json',
            'coordinates': [table['bbox'] for table in extracted_tables]
        }
    
    finally:
        # Clean up temporary file
        os.unlink(tmp_file_path)

def calculate_table_confidence(table):
    # Calculate confidence based on table characteristics
    accuracy = table.accuracy
    whitespace = table.whitespace
    
    # Higher accuracy and lower whitespace indicate better extraction
    confidence = (accuracy / 100) * (1 - whitespace / 100)
    return max(0.1, min(1.0, confidence))
EOF

zip -r table-extractor.zip lambda_function.py
```

## 🚀 **Phase 4: Deploy Lambda Functions (Week 3)**

### **Step 4.1: Create Terraform Configuration**
```bash
cd ../../infrastructure/terraform

cat > main.tf << 'EOF'
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# S3 Bucket for documents
resource "aws_s3_bucket" "documents" {
  bucket = var.s3_bucket_name
}

resource "aws_s3_bucket_versioning" "documents" {
  bucket = aws_s3_bucket.documents.id
  versioning_configuration {
    status = "Enabled"
  }
}

# Lambda execution role
resource "aws_iam_role" "lambda_execution_role" {
  name = "pdf-processor-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_s3_policy" {
  name = "lambda-s3-policy"
  role = aws_iam_role.lambda_execution_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject"
        ]
        Resource = "${aws_s3_bucket.documents.arn}/*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      }
    ]
  })
}

# Lambda functions
resource "aws_lambda_function" "pdf_parser" {
  filename         = "../../lambda-functions/pdf-parser/pdf-parser.zip"
  function_name    = "pdf-text-extractor"
  role            = aws_iam_role.lambda_execution_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.11"
  timeout         = 300

  source_code_hash = filebase64sha256("../../lambda-functions/pdf-parser/pdf-parser.zip")
}

resource "aws_lambda_function" "ocr_processor" {
  filename         = "../../lambda-functions/ocr-processor/ocr-processor.zip"
  function_name    = "ocr-processor"
  role            = aws_iam_role.lambda_execution_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.11"
  timeout         = 300

  source_code_hash = filebase64sha256("../../lambda-functions/ocr-processor/ocr-processor.zip")
}

resource "aws_lambda_function" "table_extractor" {
  filename         = "../../lambda-functions/table-extractor/table-extractor.zip"
  function_name    = "table-extractor"
  role            = aws_iam_role.lambda_execution_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.11"
  timeout         = 300

  source_code_hash = filebase64sha256("../../lambda-functions/table-extractor/table-extractor.zip")
}
EOF

cat > variables.tf << 'EOF'
variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-west-2"
}

variable "s3_bucket_name" {
  description = "S3 bucket name for document storage"
  type        = string
}
EOF

cat > terraform.tfvars << 'EOF'
aws_region = "us-west-2"
s3_bucket_name = "pdf-processor-documents-unique-suffix"
EOF

# Deploy infrastructure
terraform init
terraform plan
terraform apply -auto-approve
```

## 📊 **Phase 5: Django API Development (Week 4)**

### **Step 5.1: Create API Views**
```python
# documents/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from django.core.files.storage import default_storage
import boto3
import json
import uuid

class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    parser_classes = [MultiPartParser]
    
    def get_queryset(self):
        return Document.objects.filter(tenant=self.request.tenant)
    
    @action(detail=False, methods=['post'])
    def upload(self, request):
        try:
            file = request.FILES['file']
            document_type = request.data.get('document_type', 'unknown')
            
            # Generate unique document ID
            document_id = str(uuid.uuid4())
            
            # Upload to S3
            s3_key = f"{request.tenant.slug}/{document_id}/{file.name}"
            s3_client = boto3.client('s3')
            s3_client.upload_fileobj(
                file,
                settings.AWS_STORAGE_BUCKET_NAME,
                s3_key
            )
            
            # Create document record
            document = Document.objects.create(
                tenant=request.tenant,
                document_id=document_id,
                original_filename=file.name,
                s3_key=s3_key,
                document_type=document_type,
                status='uploaded'
            )
            
            # Trigger processing workflow
            self.trigger_processing(document)
            
            return Response({
                'document_id': document_id,
                'status': 'uploaded',
                'message': 'Document uploaded successfully'
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def trigger_processing(self, document):
        # Trigger Airflow DAG or direct Lambda invocation
        from workflows.tasks import process_document
        process_document.delay(document.id)
```

### **Step 5.2: Create Processing Tasks**
```python
# workflows/tasks.py
from celery import shared_task
import boto3
import json

@shared_task
def process_document(document_id):
    try:
        document = Document.objects.get(id=document_id)
        document.status = 'processing'
        document.save()
        
        # Get default workflow for document type
        workflow = get_default_workflow(document.document_type, document.tenant)
        
        # Process through configured parsers
        results = {}
        
        if 'text_extractor' in workflow.configuration.get('parsers', []):
            results['text'] = invoke_lambda('pdf-text-extractor', document)
        
        if 'ocr_processor' in workflow.configuration.get('parsers', []):
            results['ocr'] = invoke_lambda('ocr-processor', document)
        
        if 'table_extractor' in workflow.configuration.get('parsers', []):
            results['tables'] = invoke_lambda('table-extractor', document)
        
        # Aggregate results
        aggregated_data = aggregate_extraction_results(results)
        
        # Update document with results
        document.extracted_data = aggregated_data
        document.confidence_score = calculate_overall_confidence(results)
        document.status = 'completed'
        document.save()
        
        return f"Document {document_id} processed successfully"
        
    except Exception as e:
        document.status = 'failed'
        document.processing_details = {'error': str(e)}
        document.save()
        raise

def invoke_lambda(function_name, document):
    lambda_client = boto3.client('lambda')
    
    payload = {
        'bucket': settings.AWS_STORAGE_BUCKET_NAME,
        'key': document.s3_key
    }
    
    response = lambda_client.invoke(
        FunctionName=function_name,
        Payload=json.dumps(payload)
    )
    
    result = json.loads(response['Payload'].read())
    return json.loads(result['body'])

def aggregate_extraction_results(results):
    # Combine results from different processors
    aggregated = {
        'text_blocks': [],
        'tables': [],
        'metadata': {}
    }
    
    # Process text extraction results
    if 'text' in results:
        text_data = results['text']
        aggregated['text_blocks'] = text_data.get('text', [])
        aggregated['metadata'].update(text_data.get('metadata', {}))
    
    # Process OCR results
    if 'ocr' in results:
        ocr_data = results['ocr']
        # Merge with existing text or use as fallback
        if not aggregated['text_blocks']:
            aggregated['text_blocks'] = ocr_data.get('text', [])
    
    # Process table results
    if 'tables' in results:
        table_data = results['tables']
        aggregated['tables'] = table_data.get('tables', [])
    
    return aggregated
```

This implementation guide provides detailed step-by-step instructions for building the MVP. Each phase includes specific commands, code examples, and configuration files needed to implement the PDF processing platform. The guide covers infrastructure setup, Lambda function development, Django backend creation, and integration between components.

Would you like me to continue with the remaining phases (Frontend, Testing, and Deployment)?
