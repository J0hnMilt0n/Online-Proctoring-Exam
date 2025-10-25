from rest_framework import serializers
from .models import Exam, Question, ExamSession, Answer


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for questions"""
    
    class Meta:
        model = Question
        fields = ['id', 'question_text', 'question_type', 'marks', 'order', 'options']
        # Don't include correct_answer in responses to students


class QuestionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for questions (for instructors)"""
    
    class Meta:
        model = Question
        fields = '__all__'


class ExamSerializer(serializers.ModelSerializer):
    """Serializer for exams list"""
    
    questions_count = serializers.SerializerMethodField()
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = Exam
        fields = ['id', 'title', 'description', 'duration_minutes', 'total_marks',
                  'passing_marks', 'difficulty', 'available_from', 'available_until',
                  'questions_count', 'created_by_name', 'is_active']
    
    def get_questions_count(self, obj):
        return obj.questions.count()


class ExamDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for exam with questions"""
    
    questions = QuestionSerializer(many=True, read_only=True)
    questions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = ['id', 'title', 'description', 'duration_minutes', 'total_marks',
                  'passing_marks', 'difficulty', 'shuffle_questions', 'show_results_immediately',
                  'allow_review', 'strict_proctoring', 'require_face_verification',
                  'max_warnings_allowed', 'available_from', 'available_until',
                  'questions', 'questions_count']
    
    def get_questions_count(self, obj):
        return obj.questions.count()


class AnswerSerializer(serializers.ModelSerializer):
    """Serializer for answers"""
    
    question_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = Answer
        fields = ['id', 'question_id', 'selected_options', 'text_answer', 
                  'time_spent_seconds', 'answered_at']
        read_only_fields = ['id', 'answered_at']


class AnswerDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for answers with results"""
    
    question = QuestionSerializer(read_only=True)
    
    class Meta:
        model = Answer
        fields = ['id', 'question', 'selected_options', 'text_answer',
                  'is_correct', 'marks_obtained', 'time_spent_seconds', 'answered_at']


class ExamSessionSerializer(serializers.ModelSerializer):
    """Serializer for exam sessions"""
    
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    
    class Meta:
        model = ExamSession
        fields = ['id', 'exam', 'exam_title', 'student', 'student_name', 'status',
                  'started_at', 'ended_at', 'time_remaining', 'total_score', 'percentage',
                  'passed', 'warnings_count', 'violations_count', 'created_at']
        read_only_fields = ['id', 'student', 'created_at']


class ExamSessionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for exam session with answers"""
    
    exam = ExamDetailSerializer(read_only=True)
    answers = AnswerDetailSerializer(many=True, read_only=True)
    
    class Meta:
        model = ExamSession
        fields = ['id', 'exam', 'student', 'status', 'started_at', 'ended_at',
                  'time_remaining', 'total_score', 'percentage', 'passed',
                  'warnings_count', 'violations_count', 'tab_switch_count',
                  'window_blur_count', 'fullscreen_exit_count', 'answers']


class StartExamSerializer(serializers.Serializer):
    """Serializer for starting an exam"""
    
    exam_id = serializers.UUIDField()


class SubmitAnswerSerializer(serializers.Serializer):
    """Serializer for submitting an answer"""
    
    question_id = serializers.UUIDField()
    selected_options = serializers.ListField(child=serializers.CharField(), required=False)
    text_answer = serializers.CharField(required=False, allow_blank=True)
    time_spent_seconds = serializers.IntegerField(min_value=0)


class SubmitExamSerializer(serializers.Serializer):
    """Serializer for submitting entire exam"""
    
    session_id = serializers.UUIDField()
