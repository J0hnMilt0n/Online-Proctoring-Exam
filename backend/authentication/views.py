from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, VerificationAttempt
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    IDVerificationSerializer, FaceVerificationSerializer, VerificationAttemptSerializer
)
from .services import FaceVerificationService, IDVerificationService


class UserRegistrationView(generics.CreateAPIView):
    """API endpoint for user registration"""
    
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """API endpoint for user login"""
    
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = authenticate(
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password']
    )
    
    if user is None:
        return Response({
            'error': 'Invalid credentials'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    if not user.is_active:
        return Response({
            'error': 'User account is disabled'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'user': UserSerializer(user).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        },
        'message': 'Login successful'
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_id_view(request):
    """API endpoint for ID document verification"""
    
    serializer = IDVerificationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    id_document = serializer.validated_data['id_document']
    user = request.user
    
    # Create verification attempt
    attempt = VerificationAttempt.objects.create(
        user=user,
        verification_type='ID',
        status='PENDING'
    )
    
    try:
        # Perform ID verification using service
        verification_service = IDVerificationService()
        result = verification_service.verify_id_document(id_document, user)
        
        if result['verified']:
            # Update user
            user.id_document = id_document
            user.id_verified = True
            user.id_verified_at = timezone.now()
            user.save()
            
            # Update attempt
            attempt.status = 'SUCCESS'
            attempt.confidence_score = result.get('confidence', 1.0)
            attempt.metadata = result.get('metadata', {})
            attempt.save()
            
            return Response({
                'verified': True,
                'message': 'ID verification successful',
                'user': UserSerializer(user).data
            })
        else:
            attempt.status = 'FAILED'
            attempt.failure_reason = result.get('reason', 'Verification failed')
            attempt.save()
            
            return Response({
                'verified': False,
                'message': result.get('reason', 'ID verification failed')
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        attempt.status = 'FAILED'
        attempt.failure_reason = str(e)
        attempt.save()
        
        return Response({
            'error': 'ID verification error',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_face_view(request):
    """API endpoint for face verification"""
    
    serializer = FaceVerificationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    face_image = serializer.validated_data['face_image']
    user = request.user
    
    # Check if ID is verified first
    if not user.id_verified:
        return Response({
            'error': 'Please complete ID verification first'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Create verification attempt
    attempt = VerificationAttempt.objects.create(
        user=user,
        verification_type='FACE',
        status='PENDING'
    )
    
    try:
        # Perform face verification using service
        verification_service = FaceVerificationService()
        result = verification_service.verify_face(face_image, user)
        
        if result['verified']:
            # Update user
            user.face_image = face_image
            user.face_encoding = result.get('encoding')
            user.face_verified = True
            user.face_verified_at = timezone.now()
            user.save()
            
            # Update attempt
            attempt.status = 'SUCCESS'
            attempt.confidence_score = result.get('confidence', 1.0)
            attempt.metadata = result.get('metadata', {})
            attempt.save()
            
            return Response({
                'verified': True,
                'message': 'Face verification successful',
                'user': UserSerializer(user).data
            })
        else:
            attempt.status = 'FAILED'
            attempt.failure_reason = result.get('reason', 'Verification failed')
            attempt.save()
            
            return Response({
                'verified': False,
                'message': result.get('reason', 'Face verification failed')
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        attempt.status = 'FAILED'
        attempt.failure_reason = str(e)
        attempt.save()
        
        return Response({
            'error': 'Face verification error',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    """API endpoint to get user profile"""
    
    return Response({
        'user': UserSerializer(request.user).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verification_history_view(request):
    """API endpoint to get verification attempts history"""
    
    attempts = VerificationAttempt.objects.filter(user=request.user)
    serializer = VerificationAttemptSerializer(attempts, many=True)
    
    return Response({
        'attempts': serializer.data
    })
