from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from authentication.models import User
import uuid


class Exam(models.Model):
    """Model for exams"""
    
    DIFFICULTY_CHOICES = [
        ('EASY', 'Easy'),
        ('MEDIUM', 'Medium'),
        ('HARD', 'Hard'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    duration_minutes = models.IntegerField(validators=[MinValueValidator(1)])
    total_marks = models.IntegerField(validators=[MinValueValidator(1)])
    passing_marks = models.IntegerField(validators=[MinValueValidator(0)])
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='MEDIUM')
    
    # Exam settings
    shuffle_questions = models.BooleanField(default=True)
    show_results_immediately = models.BooleanField(default=False)
    allow_review = models.BooleanField(default=True)
    
    # Proctoring settings
    strict_proctoring = models.BooleanField(default=True)
    require_face_verification = models.BooleanField(default=True)
    max_warnings_allowed = models.IntegerField(default=5)
    
    # Dates
    available_from = models.DateTimeField()
    available_until = models.DateTimeField()
    
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_exams')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'exams'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Question(models.Model):
    """Model for exam questions"""
    
    QUESTION_TYPES = [
        ('MCQ', 'Multiple Choice'),
        ('TEXT', 'Text Answer'),
        ('TRUE_FALSE', 'True/False'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=15, choices=QUESTION_TYPES, default='MCQ')
    marks = models.IntegerField(validators=[MinValueValidator(1)])
    order = models.IntegerField(default=0)
    
    # For MCQ and True/False
    options = models.JSONField(default=list, blank=True)  # List of options
    correct_answer = models.JSONField(default=list, blank=True)  # Can be multiple for checkbox type
    
    # For text answers
    sample_answer = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'questions'
        ordering = ['exam', 'order']
    
    def __str__(self):
        return f"{self.exam.title} - Q{self.order}"


class ExamSession(models.Model):
    """Model for tracking individual exam sessions"""
    
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('TERMINATED', 'Terminated'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='sessions')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exam_sessions')
    
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='NOT_STARTED')
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    time_remaining = models.IntegerField(null=True, blank=True)  # in seconds
    
    # Scoring
    total_score = models.FloatField(default=0.0)
    percentage = models.FloatField(default=0.0)
    passed = models.BooleanField(default=False)
    
    # Proctoring
    warnings_count = models.IntegerField(default=0)
    violations_count = models.IntegerField(default=0)
    terminated_due_to_violations = models.BooleanField(default=False)
    
    # Browser security
    tab_switch_count = models.IntegerField(default=0)
    window_blur_count = models.IntegerField(default=0)
    fullscreen_exit_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'exam_sessions'
        ordering = ['-created_at']
        unique_together = ['exam', 'student']
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.title}"


class Answer(models.Model):
    """Model for student answers"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    
    # Answer can be either selected option(s) or text
    selected_options = models.JSONField(default=list, blank=True)
    text_answer = models.TextField(blank=True, null=True)
    
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.FloatField(default=0.0)
    
    # Timing
    time_spent_seconds = models.IntegerField(default=0)
    answered_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'answers'
        unique_together = ['session', 'question']
    
    def __str__(self):
        return f"{self.session.student.username} - {self.question.question_text[:50]}"
