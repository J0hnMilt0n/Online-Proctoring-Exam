from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, VerificationAttempt


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name', 
                  'phone', 'student_id', 'institution', 'department']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details"""
    
    full_name = serializers.ReadOnlyField()
    is_fully_verified = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name',
                  'phone', 'student_id', 'institution', 'department', 'profile_picture',
                  'id_verified', 'face_verified', 'is_fully_verified', 'created_at']
        read_only_fields = ['id', 'id_verified', 'face_verified', 'created_at']


class IDVerificationSerializer(serializers.Serializer):
    """Serializer for ID document verification"""
    
    id_document = serializers.ImageField(required=True)


class FaceVerificationSerializer(serializers.Serializer):
    """Serializer for face verification"""
    
    face_image = serializers.ImageField(required=True)


class VerificationAttemptSerializer(serializers.ModelSerializer):
    """Serializer for verification attempts"""
    
    class Meta:
        model = VerificationAttempt
        fields = ['id', 'verification_type', 'status', 'confidence_score', 
                  'failure_reason', 'created_at']
        read_only_fields = ['id', 'created_at']
