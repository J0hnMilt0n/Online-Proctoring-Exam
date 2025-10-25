from django.contrib import admin
from .models import Exam, Question, ExamSession, Answer


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['title', 'duration_minutes', 'total_marks', 'difficulty', 
                    'available_from', 'available_until', 'is_active']
    list_filter = ['difficulty', 'is_active', 'created_at']
    search_fields = ['title', 'description']
    date_hierarchy = 'created_at'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['exam', 'question_type', 'marks', 'order']
    list_filter = ['question_type', 'exam']
    search_fields = ['question_text']


@admin.register(ExamSession)
class ExamSessionAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam', 'status', 'total_score', 'percentage', 
                    'passed', 'warnings_count', 'started_at']
    list_filter = ['status', 'passed', 'created_at']
    search_fields = ['student__username', 'exam__title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['session', 'question', 'is_correct', 'marks_obtained']
    list_filter = ['is_correct']
    search_fields = ['session__student__username', 'question__question_text']
