from django.urls import path
from . import views

urlpatterns = [
    path('analyze-frame/', views.analyze_frame, name='analyze_frame'),
    path('warnings/<uuid:session_id>/', views.session_warnings, name='session_warnings'),
    path('statistics/<uuid:session_id>/', views.session_statistics, name='session_statistics'),
    path('export-warnings/<uuid:session_id>/', views.export_warnings_csv, name='export_warnings_csv'),
]
