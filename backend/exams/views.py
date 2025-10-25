from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db.models import Q
import random
from .models import Exam, Question, ExamSession, Answer
from .serializers import (
    ExamSerializer, ExamDetailSerializer, QuestionSerializer,
    ExamSessionSerializer, ExamSessionDetailSerializer,
    AnswerSerializer, SubmitAnswerSerializer, SubmitExamSerializer
)


class ExamViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for exams"""
    
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get available exams for the current user"""
        now = timezone.now()
        return Exam.objects.filter(
            is_active=True,
            available_from__lte=now,
            available_until__gte=now
        )
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ExamDetailSerializer
        return ExamSerializer
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start an exam session"""
        exam = self.get_object()
        user = request.user
        
        # Check if user is verified
        if exam.require_face_verification and not user.is_fully_verified:
            return Response({
                'error': 'Please complete ID and face verification before starting the exam'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if exam is available
        now = timezone.now()
        if now < exam.available_from:
            return Response({
                'error': 'Exam has not started yet'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if now > exam.available_until:
            return Response({
                'error': 'Exam has ended'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already has a session
        existing_session = ExamSession.objects.filter(exam=exam, student=user).first()
        
        if existing_session:
            if existing_session.status == 'COMPLETED':
                return Response({
                    'error': 'You have already completed this exam'
                }, status=status.HTTP_400_BAD_REQUEST)
            elif existing_session.status == 'TERMINATED':
                return Response({
                    'error': 'Your previous attempt was terminated due to violations'
                }, status=status.HTTP_403_FORBIDDEN)
            elif existing_session.status == 'IN_PROGRESS':
                # Return existing session
                serializer = ExamSessionDetailSerializer(existing_session)
                return Response({
                    'session': serializer.data,
                    'message': 'Resuming existing session'
                })
        
        # Create new session
        session = ExamSession.objects.create(
            exam=exam,
            student=user,
            status='IN_PROGRESS',
            started_at=now,
            time_remaining=exam.duration_minutes * 60
        )
        
        # Get questions (shuffle if required)
        questions = list(exam.questions.all())
        if exam.shuffle_questions:
            random.shuffle(questions)
        
        serializer = ExamSessionDetailSerializer(session)
        
        return Response({
            'session': serializer.data,
            'message': 'Exam started successfully'
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def questions(self, request, pk=None):
        """Get exam questions"""
        exam = self.get_object()
        
        # Check if user has an active session
        session = ExamSession.objects.filter(
            exam=exam,
            student=request.user,
            status='IN_PROGRESS'
        ).first()
        
        if not session:
            return Response({
                'error': 'No active session found. Please start the exam first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        questions = exam.questions.all()
        serializer = QuestionSerializer(questions, many=True)
        
        return Response({
            'questions': serializer.data
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_answer(request):
    """Submit an answer for a question"""
    
    serializer = SubmitAnswerSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    question_id = serializer.validated_data['question_id']
    question = get_object_or_404(Question, id=question_id)
    
    # Get active session
    session = ExamSession.objects.filter(
        exam=question.exam,
        student=request.user,
        status='IN_PROGRESS'
    ).first()
    
    if not session:
        return Response({
            'error': 'No active session found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Create or update answer
    answer, created = Answer.objects.get_or_create(
        session=session,
        question=question
    )
    
    answer.selected_options = serializer.validated_data.get('selected_options', [])
    answer.text_answer = serializer.validated_data.get('text_answer', '')
    answer.time_spent_seconds = serializer.validated_data['time_spent_seconds']
    
    # Auto-grade if MCQ or True/False
    if question.question_type in ['MCQ', 'TRUE_FALSE']:
        correct_answer = set(question.correct_answer)
        student_answer = set(answer.selected_options)
        
        if correct_answer == student_answer:
            answer.is_correct = True
            answer.marks_obtained = question.marks
        else:
            answer.is_correct = False
            answer.marks_obtained = 0
    
    answer.save()
    
    return Response({
        'message': 'Answer submitted successfully',
        'answer': AnswerSerializer(answer).data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_exam(request):
    """Submit the entire exam"""
    
    serializer = SubmitExamSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    session_id = serializer.validated_data['session_id']
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    
    if session.status != 'IN_PROGRESS':
        return Response({
            'error': 'Session is not in progress'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Calculate total score
    answers = session.answers.all()
    total_score = sum(answer.marks_obtained for answer in answers)
    percentage = (total_score / session.exam.total_marks) * 100 if session.exam.total_marks > 0 else 0
    passed = total_score >= session.exam.passing_marks
    
    # Update session
    session.status = 'COMPLETED'
    session.ended_at = timezone.now()
    session.total_score = total_score
    session.percentage = percentage
    session.passed = passed
    session.save()
    
    serializer = ExamSessionDetailSerializer(session)
    
    return Response({
        'session': serializer.data,
        'message': 'Exam submitted successfully'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_sessions(request):
    """Get all exam sessions for current user"""
    
    sessions = ExamSession.objects.filter(student=request.user)
    serializer = ExamSessionSerializer(sessions, many=True)
    
    return Response({
        'sessions': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def session_detail(request, session_id):
    """Get detailed session information"""
    
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    
    # Only show detailed results if exam allows or session is completed
    if session.status == 'COMPLETED' or session.exam.show_results_immediately:
        serializer = ExamSessionDetailSerializer(session)
    else:
        serializer = ExamSessionSerializer(session)
    
    return Response({
        'session': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_session_security(request, session_id):
    """Update session security counters"""
    
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    
    if session.status != 'IN_PROGRESS':
        return Response({
            'error': 'Session is not in progress'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Update counters
    if 'tab_switch' in request.data:
        session.tab_switch_count += 1
    if 'window_blur' in request.data:
        session.window_blur_count += 1
    if 'fullscreen_exit' in request.data:
        session.fullscreen_exit_count += 1
    
    session.save()
    
    return Response({
        'message': 'Security event recorded',
        'tab_switch_count': session.tab_switch_count,
        'window_blur_count': session.window_blur_count,
        'fullscreen_exit_count': session.fullscreen_exit_count
    })
