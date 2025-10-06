from django.db import models
from tenants.models import Tenant
import uuid


class Workflow(models.Model):
    """Define document processing workflows for tenants"""
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='workflows')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    # Workflow configuration
    configuration = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Document type targeting
    document_types = models.JSONField(default=list)  # List of document types this workflow applies to
    
    # Processing settings
    quality_threshold = models.FloatField(default=0.8)
    auto_approve_threshold = models.FloatField(default=0.95)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # User tracking
    created_by = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    
    class Meta:
        db_table = 'workflows'
        ordering = ['name']
        unique_together = ('tenant', 'name')
    
    def __str__(self):
        return f"{self.tenant.name} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Ensure only one default workflow per tenant
        if self.is_default:
            Workflow.objects.filter(
                tenant=self.tenant, 
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class WorkflowStep(models.Model):
    """Individual processing steps within a workflow"""
    STEP_TYPE_CHOICES = [
        ('parser', 'Parser'),
        ('validator', 'Validator'),
        ('transformer', 'Transformer'),
        ('enricher', 'Enricher'),
    ]
    
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='steps')
    name = models.CharField(max_length=255)
    step_type = models.CharField(max_length=20, choices=STEP_TYPE_CHOICES)
    
    # Step configuration
    processor_name = models.CharField(max_length=100)  # e.g., 'pdf-text-extractor'
    configuration = models.JSONField(default=dict)
    
    # Execution order and conditions
    order = models.IntegerField(default=0)
    is_required = models.BooleanField(default=True)
    condition = models.JSONField(default=dict)  # Conditions for step execution
    
    # Error handling
    retry_count = models.IntegerField(default=3)
    timeout_seconds = models.IntegerField(default=300)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'workflow_steps'
        ordering = ['order']
        unique_together = ('workflow', 'order')
    
    def __str__(self):
        return f"{self.workflow.name} - Step {self.order}: {self.name}"


class WorkflowExecution(models.Model):
    """Track workflow execution for documents"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    execution_id = models.CharField(max_length=255, unique=True, default=uuid.uuid4)
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='executions')
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE, related_name='workflow_executions')
    
    # Execution status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    current_step = models.ForeignKey(
        WorkflowStep, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='current_executions'
    )
    
    # Results and metrics
    results = models.JSONField(default=dict)
    error_details = models.JSONField(default=dict)
    execution_metrics = models.JSONField(default=dict)
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'workflow_executions'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['workflow', 'status']),
            models.Index(fields=['document']),
            models.Index(fields=['started_at']),
        ]
    
    def __str__(self):
        return f"Execution {self.execution_id} - {self.workflow.name}"
    
    @property
    def execution_time(self):
        if self.completed_at and self.started_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None


class StepExecution(models.Model):
    """Track individual step executions within workflow runs"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('skipped', 'Skipped'),
    ]
    
    workflow_execution = models.ForeignKey(
        WorkflowExecution, 
        on_delete=models.CASCADE, 
        related_name='step_executions'
    )
    workflow_step = models.ForeignKey(WorkflowStep, on_delete=models.CASCADE)
    
    # Execution details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    attempt_number = models.IntegerField(default=1)
    
    # Results
    input_data = models.JSONField(default=dict)
    output_data = models.JSONField(default=dict)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'step_executions'
        ordering = ['started_at']
        indexes = [
            models.Index(fields=['workflow_execution', 'status']),
            models.Index(fields=['started_at']),
        ]
    
    def __str__(self):
        return f"Step {self.workflow_step.name} - {self.status}"
