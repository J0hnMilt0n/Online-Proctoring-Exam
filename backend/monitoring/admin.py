from django.contrib import admin
from .models import ProctorFrame, Warning, ProctoringStatistics


@admin.register(ProctorFrame)
class ProctorFrameAdmin(admin.ModelAdmin):
    list_display = ['session', 'frame_number', 'timestamp', 'faces_detected', 
                    'looking_away', 'voice_detected']
    list_filter = ['looking_away', 'voice_detected', 'low_light', 'timestamp']
    search_fields = ['session__student__username', 'session__exam__title']
    readonly_fields = ['timestamp']


@admin.register(Warning)
class WarningAdmin(admin.ModelAdmin):
    list_display = ['session', 'warning_type', 'severity', 'timestamp', 'resolved']
    list_filter = ['warning_type', 'severity', 'resolved', 'timestamp']
    search_fields = ['session__student__username', 'description']
    readonly_fields = ['timestamp']


@admin.register(ProctoringStatistics)
class ProctoringStatisticsAdmin(admin.ModelAdmin):
    list_display = ['session', 'integrity_score', 'risk_level', 'total_frames_analyzed',
                    'warnings_count', 'created_at']
    list_filter = ['risk_level', 'created_at']
    search_fields = ['session__student__username', 'session__exam__title']
    readonly_fields = ['created_at', 'updated_at']
    
    def warnings_count(self, obj):
        return obj.session.warnings_count
    warnings_count.short_description = 'Warnings'
