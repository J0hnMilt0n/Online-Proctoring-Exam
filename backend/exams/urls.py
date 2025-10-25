from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.ExamViewSet, basename='exam')

urlpatterns = [
    path('submit-answer/', views.submit_answer, name='submit_answer'),
    path('submit-exam/', views.submit_exam, name='submit_exam'),
    path('my-sessions/', views.my_sessions, name='my_sessions'),
    path('sessions/<uuid:session_id>/', views.session_detail, name='session_detail'),
    path('sessions/<uuid:session_id>/security/', views.update_session_security, name='update_session_security'),
    path('', include(router.urls)),
]
