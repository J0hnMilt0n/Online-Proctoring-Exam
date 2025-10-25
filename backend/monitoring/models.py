from django.db import models
from exams.models import ExamSession
import uuid


class ProctorFrame(models.Model):
    """Store analysis of video frames"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE, related_name='proctor_frames')
    
    # Frame data
    frame_number = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Face detection
    faces_detected = models.IntegerField(default=0)
    face_confidence = models.FloatField(default=0.0)
    
    # Gaze tracking
    gaze_deviation_angle = models.FloatField(default=0.0)
    looking_away = models.BooleanField(default=False)
    
    # Pose estimation
    head_pose_yaw = models.FloatField(default=0.0)
    head_pose_pitch = models.FloatField(default=0.0)
    head_pose_roll = models.FloatField(default=0.0)
    
    # Object detection
    prohibited_objects = models.JSONField(default=list, blank=True)
    
    # Audio analysis
    audio_level = models.FloatField(default=0.0)
    voice_detected = models.BooleanField(default=False)
    multiple_voices = models.BooleanField(default=False)
    
    # Environment
    low_light = models.BooleanField(default=False)
    background_noise = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'proctor_frames'
        ordering = ['session', 'frame_number']
    
    def __str__(self):
        return f"Frame {self.frame_number} - Session {self.session.id}"


class Warning(models.Model):
    """Store proctoring warnings"""
    
    WARNING_TYPES = [
        ('NO_FACE', 'No Face Detected'),
        ('MULTIPLE_FACES', 'Multiple Faces Detected'),
        ('GAZE_DEVIATION', 'Looking Away from Screen'),
        ('PROHIBITED_OBJECT', 'Prohibited Object Detected'),
        ('VOICE_DETECTED', 'Voice/Speech Detected'),
        ('MULTIPLE_VOICES', 'Multiple Voices Detected'),
        ('TAB_SWITCH', 'Tab Switched'),
        ('WINDOW_BLUR', 'Window Lost Focus'),
        ('FULLSCREEN_EXIT', 'Exited Fullscreen'),
        ('LOW_LIGHT', 'Insufficient Lighting'),
        ('BACKGROUND_NOISE', 'Excessive Background Noise'),
        ('SUSPICIOUS_MOVEMENT', 'Suspicious Movement Detected'),
    ]
    
    SEVERITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE, related_name='warnings')
    frame = models.ForeignKey(ProctorFrame, on_delete=models.SET_NULL, null=True, blank=True)
    
    warning_type = models.CharField(max_length=30, choices=WARNING_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS, default='MEDIUM')
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    
    # Screenshot/evidence
    screenshot = models.ImageField(upload_to='warnings/', blank=True, null=True)
    
    # Action taken
    action_taken = models.CharField(max_length=255, blank=True, null=True)
    resolved = models.BooleanField(default=False)
    
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'warnings'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.warning_type} - {self.session.student.username}"


class ProctoringStatistics(models.Model):
    """Aggregate statistics for a proctoring session"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.OneToOneField(ExamSession, on_delete=models.CASCADE, related_name='statistics')
    
    # Frame analysis
    total_frames_analyzed = models.IntegerField(default=0)
    frames_with_violations = models.IntegerField(default=0)
    
    # Face detection stats
    avg_face_confidence = models.FloatField(default=0.0)
    no_face_count = models.IntegerField(default=0)
    multiple_faces_count = models.IntegerField(default=0)
    
    # Gaze tracking stats
    avg_gaze_deviation = models.FloatField(default=0.0)
    looking_away_count = models.IntegerField(default=0)
    looking_away_duration_seconds = models.IntegerField(default=0)
    
    # Object detection stats
    prohibited_objects_detected = models.JSONField(default=dict, blank=True)
    total_object_violations = models.IntegerField(default=0)
    
    # Audio stats
    avg_audio_level = models.FloatField(default=0.0)
    voice_detected_count = models.IntegerField(default=0)
    multiple_voices_count = models.IntegerField(default=0)
    
    # Browser security stats
    tab_switches = models.IntegerField(default=0)
    window_blurs = models.IntegerField(default=0)
    fullscreen_exits = models.IntegerField(default=0)
    
    # Overall assessment
    integrity_score = models.FloatField(default=100.0)  # Out of 100
    risk_level = models.CharField(max_length=10, choices=[
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
        ('CRITICAL', 'Critical Risk'),
    ], default='LOW')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'proctoring_statistics'
    
    def __str__(self):
        return f"Statistics - {self.session.student.username} - {self.session.exam.title}"
    
    def calculate_integrity_score(self):
        """Calculate overall integrity score"""
        penalties = {
            'no_face': 5,
            'multiple_faces': 10,
            'looking_away': 2,
            'prohibited_object': 15,
            'voice_detected': 5,
            'multiple_voices': 10,
            'tab_switch': 8,
            'window_blur': 3,
            'fullscreen_exit': 10,
        }
        
        total_penalty = 0
        total_penalty += self.no_face_count * penalties['no_face']
        total_penalty += self.multiple_faces_count * penalties['multiple_faces']
        total_penalty += self.looking_away_count * penalties['looking_away']
        total_penalty += self.total_object_violations * penalties['prohibited_object']
        total_penalty += self.voice_detected_count * penalties['voice_detected']
        total_penalty += self.multiple_voices_count * penalties['multiple_voices']
        total_penalty += self.tab_switches * penalties['tab_switch']
        total_penalty += self.window_blurs * penalties['window_blur']
        total_penalty += self.fullscreen_exits * penalties['fullscreen_exit']
        
        self.integrity_score = max(0, 100 - total_penalty)
        
        # Determine risk level
        if self.integrity_score >= 90:
            self.risk_level = 'LOW'
        elif self.integrity_score >= 70:
            self.risk_level = 'MEDIUM'
        elif self.integrity_score >= 50:
            self.risk_level = 'HIGH'
        else:
            self.risk_level = 'CRITICAL'
        
        self.save()
        return self.integrity_score
