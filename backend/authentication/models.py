from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import FileExtensionValidator
import uuid


class User(AbstractUser):
    """Custom User model with additional fields for proctoring"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    
    # ID Verification
    id_document = models.ImageField(
        upload_to='id_documents/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'pdf'])],
        blank=True,
        null=True
    )
    id_verified = models.BooleanField(default=False)
    id_verified_at = models.DateTimeField(blank=True, null=True)
    
    # Face Verification
    face_image = models.ImageField(
        upload_to='face_images/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])],
        blank=True,
        null=True
    )
    face_encoding = models.BinaryField(blank=True, null=True)
    face_verified = models.BooleanField(default=False)
    face_verified_at = models.DateTimeField(blank=True, null=True)
    
    # Student Details
    student_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    institution = models.CharField(max_length=255, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    
    # Profile
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} - {self.email}"
    
    @property
    def is_fully_verified(self):
        """Check if user has completed all verification steps"""
        return self.id_verified and self.face_verified
    
    @property
    def full_name(self):
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip() or self.username


class VerificationAttempt(models.Model):
    """Track verification attempts for audit purposes"""
    
    VERIFICATION_TYPES = [
        ('ID', 'ID Verification'),
        ('FACE', 'Face Verification'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verification_attempts')
    verification_type = models.CharField(max_length=10, choices=VERIFICATION_TYPES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    confidence_score = models.FloatField(blank=True, null=True)
    failure_reason = models.TextField(blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'verification_attempts'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.verification_type} - {self.status}"
