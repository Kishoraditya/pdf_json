from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404
from .models import Tenant, TenantUser


class TenantMiddleware:
    """
    Middleware to handle multi-tenant requests.
    Determines tenant from subdomain or header and attaches to request.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Determine tenant from request
        tenant = self.get_tenant_from_request(request)
        
        if tenant:
            request.tenant = tenant
            
            # Check if user has access to this tenant
            if request.user.is_authenticated:
                if not self.user_has_tenant_access(request.user, tenant):
                    return HttpResponseForbidden("Access denied to this tenant")
        else:
            request.tenant = None

        response = self.get_response(request)
        return response

    def get_tenant_from_request(self, request):
        """
        Extract tenant from request using multiple methods:
        1. X-Tenant-Slug header
        2. Subdomain
        3. Query parameter (for development)
        """
        tenant_slug = None
        
        # Method 1: Check X-Tenant-Slug header
        tenant_slug = request.META.get('HTTP_X_TENANT_SLUG')
        
        # Method 2: Extract from subdomain
        if not tenant_slug:
            host = request.get_host().lower()
            if '.' in host:
                subdomain = host.split('.')[0]
                if subdomain != 'www' and subdomain != 'api':
                    tenant_slug = subdomain
        
        # Method 3: Check query parameter (development only)
        if not tenant_slug and request.GET.get('tenant'):
            tenant_slug = request.GET.get('tenant')
        
        # Get tenant from database
        if tenant_slug:
            try:
                return Tenant.objects.get(slug=tenant_slug, is_active=True)
            except Tenant.DoesNotExist:
                return None
        
        return None

    def user_has_tenant_access(self, user, tenant):
        """Check if user has access to the specified tenant"""
        if user.is_superuser:
            return True
        
        return TenantUser.objects.filter(
            user=user, 
            tenant=tenant, 
            is_active=True
        ).exists()


class TenantRequiredMixin:
    """
    Mixin for views that require a tenant context.
    Can be used with Django class-based views.
    """
    
    def dispatch(self, request, *args, **kwargs):
        if not hasattr(request, 'tenant') or request.tenant is None:
            return HttpResponseForbidden("Tenant context required")
        return super().dispatch(request, *args, **kwargs)


def tenant_required(view_func):
    """
    Decorator for function-based views that require tenant context.
    """
    def wrapper(request, *args, **kwargs):
        if not hasattr(request, 'tenant') or request.tenant is None:
            return HttpResponseForbidden("Tenant context required")
        return view_func(request, *args, **kwargs)
    return wrapper
