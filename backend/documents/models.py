from django.db import models
from tenants.models import Tenant
import uuid


class Document(models.Model):
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('reviewing', 'Under Review'),
    ]
    
    DOCUMENT_TYPE_CHOICES = [
        ('invoice', 'Invoice'),
        ('receipt', 'Receipt'),
        ('contract', 'Contract'),
        ('report', 'Report'),
        ('form', 'Form'),
        ('other', 'Other'),
    ]
    
    # Primary identifiers
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='documents')
    document_id = models.CharField(max_length=255, unique=True, default=uuid.uuid4)
    original_filename = models.CharField(max_length=255)
    
    # Storage information
    s3_key = models.CharField(max_length=500)
    file_size = models.BigIntegerField(null=True, blank=True)  # in bytes
    file_hash = models.CharField(max_length=64, blank=True)  # SHA-256 hash
    
    # Document metadata
    document_type = models.CharField(max_length=100, choices=DOCUMENT_TYPE_CHOICES, default='other')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    
    # Processing results
    confidence_score = models.FloatField(null=True, blank=True)
    extracted_data = models.JSONField(default=dict)
    processing_details = models.JSONField(default=dict)
    
    # Quality metrics
    quality_score = models.FloatField(null=True, blank=True)
    requires_review = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # User tracking
    uploaded_by = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='uploaded_documents'
    )
    
    class Meta:
        db_table = 'documents'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'status']),
            models.Index(fields=['tenant', 'document_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.document_id} - {self.original_filename}"
    
    @property
    def is_processed(self):
        return self.status in ['completed', 'failed']
    
    @property
    def processing_time(self):
        if self.processed_at and self.created_at:
            return (self.processed_at - self.created_at).total_seconds()
        return None


class DocumentVersion(models.Model):
    """Track document processing versions and revisions"""
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='versions')
    version_number = models.IntegerField(default=1)
    
    # Processing configuration used
    workflow_config = models.JSONField(default=dict)
    processors_used = models.JSONField(default=list)
    
    # Results for this version
    extracted_data = models.JSONField(default=dict)
    confidence_score = models.FloatField(null=True, blank=True)
    quality_metrics = models.JSONField(default=dict)
    
    # Version metadata
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'document_versions'
        unique_together = ('document', 'version_number')
        ordering = ['-version_number']
    
    def __str__(self):
        return f"{self.document.document_id} v{self.version_number}"


class ProcessingLog(models.Model):
    """Log processing steps and errors for debugging"""
    LOG_LEVEL_CHOICES = [
        ('debug', 'Debug'),
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='processing_logs')
    level = models.CharField(max_length=10, choices=LOG_LEVEL_CHOICES, default='info')
    processor = models.CharField(max_length=100)  # e.g., 'pdf-text-extractor'
    message = models.TextField()
    details = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'processing_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['document', 'level']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.document.document_id} - {self.level}: {self.message[:50]}"
