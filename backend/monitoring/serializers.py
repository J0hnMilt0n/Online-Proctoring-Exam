from rest_framework import serializers
from .models import ProctorFrame, Warning, ProctoringStatistics


class ProctorFrameSerializer(serializers.ModelSerializer):
    """Serializer for proctor frames"""
    
    class Meta:
        model = ProctorFrame
        fields = ['id', 'frame_number', 'timestamp', 'faces_detected', 'face_confidence',
                  'gaze_deviation_angle', 'looking_away', 'head_pose_yaw', 'head_pose_pitch',
                  'prohibited_objects', 'audio_level', 'voice_detected', 'multiple_voices',
                  'low_light', 'background_noise']
        read_only_fields = ['id', 'timestamp']


class WarningSerializer(serializers.ModelSerializer):
    """Serializer for warnings"""
    
    class Meta:
        model = Warning
        fields = ['id', 'warning_type', 'severity', 'description', 'metadata',
                  'screenshot', 'action_taken', 'resolved', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class ProctoringStatisticsSerializer(serializers.ModelSerializer):
    """Serializer for proctoring statistics"""
    
    class Meta:
        model = ProctoringStatistics
        fields = ['id', 'total_frames_analyzed', 'frames_with_violations',
                  'avg_face_confidence', 'no_face_count', 'multiple_faces_count',
                  'avg_gaze_deviation', 'looking_away_count', 'looking_away_duration_seconds',
                  'prohibited_objects_detected', 'total_object_violations',
                  'avg_audio_level', 'voice_detected_count', 'multiple_voices_count',
                  'tab_switches', 'window_blurs', 'fullscreen_exits',
                  'integrity_score', 'risk_level', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class AnalyzeFrameSerializer(serializers.Serializer):
    """Serializer for frame analysis request"""
    
    session_id = serializers.UUIDField()
    frame_data = serializers.CharField()  # Base64 encoded image
    frame_number = serializers.IntegerField()
    audio_data = serializers.CharField(required=False, allow_blank=True)  # Base64 encoded audio
