# products/permissions.py

from rest_framework import permissions

class IsMerchantOwner(permissions.BasePermission):
    """Check if user owns the merchant record"""
    
    def has_object_permission(self, request, view, obj):
        # For merchant instances
        if hasattr(obj, 'merchant_id'):
            return obj.merchant_id == request.merchant.merchant_id
        # For product instances
        elif hasattr(obj, 'merchant'):
            return obj.merchant.merchant_id == request.merchant.merchant_id
        return False

class MerchantProductPermission(permissions.BasePermission):
    """Permission for merchant-scoped product operations"""
    
    def has_permission(self, request, view):
        # Merchant ID should be in view kwargs for nested routes
        merchant_id = view.kwargs.get('merchant_pk')
        if merchant_id:
            # In a real implementation, this would check against the authenticated merchant
            # For now, we'll assume the merchant is set in request
            return hasattr(request, 'merchant') and request.merchant.merchant_id == merchant_id
        return True