# 🚀 MVP Implementation Guide: Part 2 - Frontend, Testing & Deployment

## 🎨 **Phase 6: React Frontend Development (Week 5)**

### **Step 6.1: Frontend Setup**
```bash
cd frontend

# Create React app with TypeScript
npx create-react-app . --template typescript
npm install @types/react @types/react-dom

# Install additional dependencies
npm install axios react-router-dom @types/react-router-dom
npm install @mui/material @emotion/react @emotion/styled
npm install @mui/icons-material @mui/lab
npm install react-dropzone react-flow-renderer
npm install recharts date-fns
```

### **Step 6.2: Main App Component**
```typescript
// src/App.tsx
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Dashboard from './components/Dashboard';
import DocumentUpload from './components/DocumentUpload';
import WorkflowBuilder from './components/WorkflowBuilder';
import DocumentList from './components/DocumentList';
import Layout from './components/Layout';

const theme = createTheme({
  palette: {
    primary: { main: '#1976d2' },
    secondary: { main: '#dc004e' },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<DocumentUpload />} />
            <Route path="/workflows" element={<WorkflowBuilder />} />
            <Route path="/documents" element={<DocumentList />} />
          </Routes>
        </Layout>
      </Router>
    </ThemeProvider>
  );
}

export default App;
```

### **Step 6.3: Document Upload Component**
```typescript
// src/components/DocumentUpload.tsx
import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Box, Paper, Typography, Button, LinearProgress } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import axios from 'axios';

const DocumentUpload: React.FC = () => {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const onDrop = async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', 'invoice');

    try {
      const response = await axios.post('/api/documents/upload/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round(
            (progressEvent.loaded * 100) / (progressEvent.total || 1)
          );
          setUploadProgress(progress);
        },
      });

      console.log('Upload successful:', response.data);
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    multiple: false,
  });

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Upload Document
      </Typography>
      
      <Paper
        {...getRootProps()}
        sx={{
          p: 4,
          textAlign: 'center',
          border: '2px dashed #ccc',
          cursor: 'pointer',
          '&:hover': { borderColor: 'primary.main' },
        }}
      >
        <input {...getInputProps()} />
        <CloudUploadIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
        
        {isDragActive ? (
          <Typography>Drop the PDF here...</Typography>
        ) : (
          <Typography>
            Drag & drop a PDF file here, or click to select
          </Typography>
        )}
        
        {uploading && (
          <Box sx={{ mt: 2 }}>
            <LinearProgress variant="determinate" value={uploadProgress} />
            <Typography variant="body2" sx={{ mt: 1 }}>
              Uploading... {uploadProgress}%
            </Typography>
          </Box>
        )}
      </Paper>
    </Box>
  );
};

export default DocumentUpload;
```

### **Step 6.4: Visual Workflow Builder**
```typescript
// src/components/WorkflowBuilder.tsx
import React, { useState, useCallback } from 'react';
import ReactFlow, {
  Node,
  Edge,
  addEdge,
  Connection,
  useNodesState,
  useEdgesState,
} from 'react-flow-renderer';
import { Box, Paper, Typography, Button, Drawer } from '@mui/material';
import ParserNodeComponent from './ParserNodeComponent';

const nodeTypes = {
  parserNode: ParserNodeComponent,
};

const initialNodes: Node[] = [
  {
    id: '1',
    type: 'parserNode',
    position: { x: 100, y: 100 },
    data: { label: 'PDF Text Extractor', type: 'text_extractor' },
  },
];

const WorkflowBuilder: React.FC = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const addParserNode = (parserType: string) => {
    const newNode: Node = {
      id: `${nodes.length + 1}`,
      type: 'parserNode',
      position: { x: Math.random() * 400, y: Math.random() * 400 },
      data: { label: parserType, type: parserType },
    };
    setNodes((nds) => [...nds, newNode]);
    setDrawerOpen(false);
  };

  return (
    <Box sx={{ height: '100vh', display: 'flex' }}>
      <Box sx={{ flex: 1 }}>
        <Typography variant="h4" sx={{ p: 2 }}>
          Workflow Builder
        </Typography>
        
        <Button
          variant="contained"
          onClick={() => setDrawerOpen(true)}
          sx={{ m: 2 }}
        >
          Add Parser
        </Button>

        <Paper sx={{ height: 'calc(100vh - 120px)', m: 2 }}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            nodeTypes={nodeTypes}
            fitView
          />
        </Paper>
      </Box>

      <Drawer
        anchor="right"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
      >
        <Box sx={{ width: 300, p: 2 }}>
          <Typography variant="h6" gutterBottom>
            Available Parsers
          </Typography>
          
          {['Text Extractor', 'OCR Processor', 'Table Extractor'].map((parser) => (
            <Button
              key={parser}
              fullWidth
              variant="outlined"
              onClick={() => addParserNode(parser)}
              sx={{ mb: 1 }}
            >
              {parser}
            </Button>
          ))}
        </Box>
      </Drawer>
    </Box>
  );
};

export default WorkflowBuilder;
```

## 🧪 **Phase 7: Testing & Validation (Week 6)**

### **Step 7.1: Backend Testing Setup**
```bash
cd backend

# Install testing dependencies
pip install pytest pytest-django pytest-cov factory-boy

# Create pytest configuration
cat > pytest.ini << 'EOF'
[tool:pytest]
DJANGO_SETTINGS_MODULE = config.settings
python_files = tests.py test_*.py *_tests.py
addopts = --cov=. --cov-report=html --cov-report=term-missing
EOF
```

### **Step 7.2: Model Tests**
```python
# tests/test_models.py
import pytest
from django.test import TestCase
from tenants.models import Tenant, TenantUser
from documents.models import Document
from django.contrib.auth.models import User

class TestTenantModel(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company"
        )

    def test_tenant_creation(self):
        self.assertEqual(self.tenant.name, "Test Company")
        self.assertEqual(self.tenant.slug, "test-company")
        self.assertTrue(self.tenant.is_active)

    def test_tenant_str_representation(self):
        self.assertEqual(str(self.tenant), "Test Company")

class TestDocumentModel(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company"
        )
        self.document = Document.objects.create(
            tenant=self.tenant,
            document_id="test-doc-123",
            original_filename="test.pdf",
            s3_key="test-company/test-doc-123/test.pdf",
            document_type="invoice"
        )

    def test_document_creation(self):
        self.assertEqual(self.document.document_id, "test-doc-123")
        self.assertEqual(self.document.status, "uploaded")
        self.assertEqual(self.document.tenant, self.tenant)
```

### **Step 7.3: API Tests**
```python
# tests/test_api.py
import pytest
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from tenants.models import Tenant
from documents.models import Document
from django.core.files.uploadedfile import SimpleUploadedFile

class TestDocumentAPI(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company"
        )
        self.client.force_authenticate(user=self.user)

    def test_document_upload(self):
        # Create a mock PDF file
        pdf_content = b'%PDF-1.4 mock pdf content'
        pdf_file = SimpleUploadedFile(
            "test.pdf",
            pdf_content,
            content_type="application/pdf"
        )

        response = self.client.post('/api/documents/upload/', {
            'file': pdf_file,
            'document_type': 'invoice'
        }, format='multipart')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('document_id', response.data)
        self.assertEqual(response.data['status'], 'uploaded')

    def test_document_list(self):
        # Create test document
        Document.objects.create(
            tenant=self.tenant,
            document_id="test-doc-123",
            original_filename="test.pdf",
            s3_key="test-company/test-doc-123/test.pdf",
            document_type="invoice"
        )

        response = self.client.get('/api/documents/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
```

### **Step 7.4: Lambda Function Tests**
```python
# tests/test_lambda_functions.py
import json
import pytest
from unittest.mock import patch, MagicMock
from lambda_functions.pdf_parser.lambda_function import lambda_handler

class TestPDFParserLambda:
    @patch('lambda_functions.pdf_parser.lambda_function.boto3')
    @patch('lambda_functions.pdf_parser.lambda_function.pdfplumber')
    def test_pdf_text_extraction(self, mock_pdfplumber, mock_boto3):
        # Mock S3 response
        mock_s3_client = MagicMock()
        mock_boto3.client.return_value = mock_s3_client
        mock_s3_client.get_object.return_value = {
            'Body': MagicMock(read=lambda: b'mock pdf content')
        }

        # Mock pdfplumber response
        mock_pdf = MagicMock()
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Sample text from PDF"
        mock_page.chars = [{'char': 'S'}, {'char': 'a'}]
        mock_page.bbox = [0, 0, 100, 100]
        mock_pdf.pages = [mock_page]
        mock_pdfplumber.open.return_value.__enter__.return_value = mock_pdf

        # Test event
        event = {
            'bucket': 'test-bucket',
            'key': 'test-key.pdf'
        }

        # Execute lambda
        result = lambda_handler(event, {})

        # Assertions
        assert result['statusCode'] == 200
        body = json.loads(result['body'])
        assert 'text' in body
        assert body['processor'] == 'pdf-text-extractor'
```

### **Step 7.5: Integration Tests**
```python
# tests/test_integration.py
import pytest
from django.test import TransactionTestCase
from unittest.mock import patch
from documents.models import Document
from workflows.tasks import process_document
from tenants.models import Tenant

class TestDocumentProcessingIntegration(TransactionTestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company"
        )
        self.document = Document.objects.create(
            tenant=self.tenant,
            document_id="test-doc-123",
            original_filename="test.pdf",
            s3_key="test-company/test-doc-123/test.pdf",
            document_type="invoice"
        )

    @patch('workflows.tasks.invoke_lambda')
    def test_document_processing_workflow(self, mock_invoke_lambda):
        # Mock lambda responses
        mock_invoke_lambda.return_value = {
            'text': [{'page': 1, 'text': 'Sample invoice text'}],
            'confidence': 0.95,
            'processor': 'pdf-text-extractor'
        }

        # Process document
        result = process_document(self.document.id)

        # Verify processing
        self.document.refresh_from_db()
        self.assertEqual(self.document.status, 'completed')
        self.assertIsNotNone(self.document.extracted_data)
        self.assertGreater(self.document.confidence_score, 0)
```

## 🚀 **Phase 8: Production Deployment (Week 7)**

### **Step 8.1: Production Docker Configuration**
```bash
# Create production Dockerfile
cat > Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY backend/requirements/ requirements/
RUN pip install --no-cache-dir -r requirements/base.txt

# Copy application code
COPY backend/ .

# Collect static files
RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
EOF

# Create production docker-compose
cat > docker-compose.prod.yml << 'EOF'
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://postgres:password@db:5432/pdf_processor
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - static_volume:/app/staticfiles

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: pdf_processor
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/staticfiles
    depends_on:
      - web

volumes:
  postgres_data:
  redis_data:
  static_volume:
EOF
```

### **Step 8.2: Nginx Configuration**
```nginx
# nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream web {
        server web:8000;
    }

    server {
        listen 80;
        server_name localhost;

        location / {
            proxy_pass http://web;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header Host $host;
            proxy_redirect off;
        }

        location /static/ {
            alias /app/staticfiles/;
        }

        client_max_body_size 100M;
    }
}
```

### **Step 8.3: Production Terraform**
```hcl
# infrastructure/terraform/production.tf
resource "aws_ecs_cluster" "pdf_processor" {
  name = "pdf-processor-cluster"
}

resource "aws_ecs_task_definition" "web" {
  family                   = "pdf-processor-web"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = 512
  memory                   = 1024
  execution_role_arn       = aws_iam_role.ecs_execution_role.arn

  container_definitions = jsonencode([
    {
      name  = "web"
      image = "${aws_ecr_repository.pdf_processor.repository_url}:latest"
      portMappings = [
        {
          containerPort = 8000
          hostPort      = 8000
        }
      ]
      environment = [
        {
          name  = "DATABASE_URL"
          value = "postgresql://${aws_db_instance.postgres.username}:${aws_db_instance.postgres.password}@${aws_db_instance.postgres.endpoint}/${aws_db_instance.postgres.db_name}"
        }
      ]
    }
  ])
}

resource "aws_ecs_service" "web" {
  name            = "pdf-processor-web"
  cluster         = aws_ecs_cluster.pdf_processor.id
  task_definition = aws_ecs_task_definition.web.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = aws_subnet.private[*].id
    security_groups = [aws_security_group.ecs_tasks.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.web.arn
    container_name   = "web"
    container_port   = 8000
  }
}
```

### **Step 8.4: Deployment Scripts**
```bash
# scripts/deploy.sh
#!/bin/bash
set -e

echo "Building Docker image..."
docker build -t pdf-processor:latest .

echo "Pushing to ECR..."
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin $ECR_REPOSITORY
docker tag pdf-processor:latest $ECR_REPOSITORY:latest
docker push $ECR_REPOSITORY:latest

echo "Updating ECS service..."
aws ecs update-service --cluster pdf-processor-cluster --service pdf-processor-web --force-new-deployment

echo "Running database migrations..."
aws ecs run-task --cluster pdf-processor-cluster --task-definition pdf-processor-migrate --launch-type FARGATE

echo "Deployment complete!"
```

## ✅ **Phase 9: Final Testing & Validation**

### **Step 9.1: End-to-End Testing**
```bash
# Run all tests
cd backend
python -m pytest tests/ -v --cov=.

# Run frontend tests
cd ../frontend
npm test

# Run integration tests
python manage.py test tests.test_integration
```

### **Step 9.2: Performance Testing**
```python
# tests/test_performance.py
import time
import concurrent.futures
from django.test import TestCase
from django.test.client import Client

class PerformanceTests(TestCase):
    def test_concurrent_uploads(self):
        """Test system handles multiple concurrent uploads"""
        client = Client()
        
        def upload_document():
            # Simulate document upload
            start_time = time.time()
            response = client.post('/api/documents/upload/', {
                'file': self.create_test_pdf(),
                'document_type': 'invoice'
            })
            end_time = time.time()
            return response.status_code, end_time - start_time

        # Test 10 concurrent uploads
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(upload_document) for _ in range(10)]
            results = [future.result() for future in futures]

        # Verify all uploads succeeded within reasonable time
        for status_code, duration in results:
            self.assertEqual(status_code, 200)
            self.assertLess(duration, 30)  # Should complete within 30 seconds
```

This completes the comprehensive MVP implementation guide with detailed steps for frontend development, testing, and production deployment. The guide provides everything needed to build and deploy the PDF processing platform MVP.
