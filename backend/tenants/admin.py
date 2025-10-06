from django.contrib import admin
from .models import Tenant, TenantUser, TenantSettings


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'subscription_tier', 'is_active', 'created_at']
    list_filter = ['subscription_tier', 'is_active', 'created_at']
    search_fields = ['name', 'slug', 'contact_email']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'is_active')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'contact_phone')
        }),
        ('Subscription', {
            'fields': ('subscription_tier', 'max_documents_per_month', 'max_storage_gb')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(TenantUser)
class TenantUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'tenant', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at', 'tenant']
    search_fields = ['user__username', 'user__email', 'tenant__name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('User Assignment', {
            'fields': ('tenant', 'user', 'role', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(TenantSettings)
class TenantSettingsAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'auto_process_documents', 'email_notifications', 'api_rate_limit']
    list_filter = ['auto_process_documents', 'email_notifications']
    search_fields = ['tenant__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Processing Settings', {
            'fields': ('tenant', 'default_workflow_id', 'auto_process_documents', 'quality_threshold')
        }),
        ('Notifications', {
            'fields': ('email_notifications', 'webhook_url', 'webhook_secret')
        }),
        ('API Configuration', {
            'fields': ('api_rate_limit',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
