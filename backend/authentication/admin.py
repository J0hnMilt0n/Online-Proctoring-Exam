from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, VerificationAttempt


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for User model"""
    
    list_display = ['username', 'email', 'student_id', 'id_verified', 'face_verified', 'is_active']
    list_filter = ['id_verified', 'face_verified', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'student_id', 'first_name', 'last_name']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Student Information', {
            'fields': ('student_id', 'institution', 'department', 'phone')
        }),
        ('Verification', {
            'fields': ('id_document', 'id_verified', 'id_verified_at', 
                      'face_image', 'face_verified', 'face_verified_at')
        }),
        ('Profile', {
            'fields': ('profile_picture',)
        }),
    )


@admin.register(VerificationAttempt)
class VerificationAttemptAdmin(admin.ModelAdmin):
    """Admin interface for VerificationAttempt model"""
    
    list_display = ['user', 'verification_type', 'status', 'confidence_score', 'created_at']
    list_filter = ['verification_type', 'status', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at']
