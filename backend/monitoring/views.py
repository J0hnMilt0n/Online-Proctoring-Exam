from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from exams.models import ExamSession
from .models import ProctorFrame, Warning, ProctoringStatistics
from .serializers import (
    ProctorFrameSerializer, WarningSerializer, 
    ProctoringStatisticsSerializer, AnalyzeFrameSerializer
)
from .ai_services import ProctoringEngine
import base64
import numpy as np
import cv2
import io
import csv
from django.http import HttpResponse
import logging

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyze_frame(request):
    """Analyze a video frame for proctoring violations"""
    
    serializer = AnalyzeFrameSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    session_id = serializer.validated_data['session_id']
    frame_data = serializer.validated_data['frame_data']
    frame_number = serializer.validated_data['frame_number']
    audio_data = serializer.validated_data.get('audio_data')
    
    # Get session
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    
    if session.status != 'IN_PROGRESS':
        return Response({
            'error': 'Session is not in progress'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Decode base64 image
        image_data = base64.b64decode(frame_data.split(',')[1] if ',' in frame_data else frame_data)
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Decode audio if provided
        audio_array = None
        if audio_data:
            audio_bytes = base64.b64decode(audio_data.split(',')[1] if ',' in audio_data else audio_data)
            audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
        
        # Analyze frame using AI engine
        engine = ProctoringEngine()
        analysis_results = engine.analyze_frame(image, audio_array)
        
        # Create ProctorFrame record
        proctor_frame = ProctorFrame.objects.create(
            session=session,
            frame_number=frame_number,
            faces_detected=analysis_results.get('faces_count', 0),
            face_confidence=analysis_results.get('avg_confidence', 0.0),
            gaze_deviation_angle=analysis_results.get('gaze_deviation', 0.0),
            looking_away=analysis_results.get('looking_away', False),
            head_pose_yaw=analysis_results.get('head_pose', {}).get('yaw', 0.0),
            head_pose_pitch=analysis_results.get('head_pose', {}).get('pitch', 0.0),
            head_pose_roll=analysis_results.get('head_pose', {}).get('roll', 0.0),
            prohibited_objects=analysis_results.get('prohibited_objects', []),
            audio_level=analysis_results.get('audio_level', 0.0),
            voice_detected=analysis_results.get('voice_detected', False),
            multiple_voices=analysis_results.get('multiple_voices', False),
            low_light=analysis_results.get('low_light', False),
            background_noise=analysis_results.get('background_noise', False),
        )
        
        # Create warnings for violations
        warnings_created = []
        for violation in analysis_results.get('violations', []):
            warning = Warning.objects.create(
                session=session,
                frame=proctor_frame,
                warning_type=violation['type'],
                severity=violation['severity'],
                description=violation['description'],
                metadata=analysis_results
            )
            warnings_created.append(warning)
            
            # Update session warning count
            session.warnings_count += 1
        
        # Check if max warnings exceeded
        if session.warnings_count >= session.exam.max_warnings_allowed:
            session.status = 'TERMINATED'
            session.terminated_due_to_violations = True
            session.ended_at = timezone.now()
        
        session.save()
        
        # Update statistics
        update_statistics(session, analysis_results)
        
        return Response({
            'analysis': analysis_results,
            'warnings': WarningSerializer(warnings_created, many=True).data,
            'session_status': session.status,
            'warnings_count': session.warnings_count,
            'max_warnings': session.exam.max_warnings_allowed
        })
    
    except Exception as e:
        logger.error(f"Error analyzing frame: {e}")
        return Response({
            'error': 'Failed to analyze frame',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def session_warnings(request, session_id):
    """Get all warnings for a session"""
    
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    warnings = Warning.objects.filter(session=session)
    serializer = WarningSerializer(warnings, many=True)
    
    return Response({
        'warnings': serializer.data,
        'total_count': warnings.count()
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def session_statistics(request, session_id):
    """Get proctoring statistics for a session"""
    
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    
    try:
        statistics = ProctoringStatistics.objects.get(session=session)
        statistics.calculate_integrity_score()
        serializer = ProctoringStatisticsSerializer(statistics)
        
        return Response({
            'statistics': serializer.data
        })
    
    except ProctoringStatistics.DoesNotExist:
        return Response({
            'error': 'No statistics available for this session'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_warnings_csv(request, session_id):
    """Export warnings to CSV file"""
    
    session = get_object_or_404(ExamSession, id=session_id, student=request.user)
    warnings = Warning.objects.filter(session=session)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="warnings_{session_id}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Timestamp', 'Warning Type', 'Severity', 'Description', 'Resolved'])
    
    for warning in warnings:
        writer.writerow([
            warning.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            warning.get_warning_type_display(),
            warning.get_severity_display(),
            warning.description,
            'Yes' if warning.resolved else 'No'
        ])
    
    return response


def update_statistics(session: ExamSession, analysis_results: dict):
    """Update proctoring statistics for a session"""
    
    stats, created = ProctoringStatistics.objects.get_or_create(session=session)
    
    # Update frame counts
    stats.total_frames_analyzed += 1
    if analysis_results.get('has_violations', False):
        stats.frames_with_violations += 1
    
    # Update face detection stats
    faces_count = analysis_results.get('faces_count', 0)
    if faces_count == 0:
        stats.no_face_count += 1
    elif faces_count > 1:
        stats.multiple_faces_count += 1
    
    # Update running average of face confidence
    avg_conf = analysis_results.get('avg_confidence', 0.0)
    stats.avg_face_confidence = (
        (stats.avg_face_confidence * (stats.total_frames_analyzed - 1) + avg_conf) 
        / stats.total_frames_analyzed
    )
    
    # Update gaze tracking stats
    gaze_dev = analysis_results.get('gaze_deviation', 0.0)
    stats.avg_gaze_deviation = (
        (stats.avg_gaze_deviation * (stats.total_frames_analyzed - 1) + gaze_dev)
        / stats.total_frames_analyzed
    )
    
    if analysis_results.get('looking_away', False):
        stats.looking_away_count += 1
        stats.looking_away_duration_seconds += 2  # Approximate 2 seconds per frame
    
    # Update object detection stats
    prohibited_objs = analysis_results.get('prohibited_objects', [])
    if prohibited_objs:
        stats.total_object_violations += len(prohibited_objs)
        for obj in prohibited_objs:
            obj_class = obj.get('class', 'unknown')
            if obj_class not in stats.prohibited_objects_detected:
                stats.prohibited_objects_detected[obj_class] = 0
            stats.prohibited_objects_detected[obj_class] += 1
    
    # Update audio stats
    audio_level = analysis_results.get('audio_level', 0.0)
    stats.avg_audio_level = (
        (stats.avg_audio_level * (stats.total_frames_analyzed - 1) + audio_level)
        / stats.total_frames_analyzed
    )
    
    if analysis_results.get('voice_detected', False):
        stats.voice_detected_count += 1
    
    if analysis_results.get('multiple_voices', False):
        stats.multiple_voices_count += 1
    
    # Update browser security stats from session
    stats.tab_switches = session.tab_switch_count
    stats.window_blurs = session.window_blur_count
    stats.fullscreen_exits = session.fullscreen_exit_count
    
    stats.save()
    stats.calculate_integrity_score()
