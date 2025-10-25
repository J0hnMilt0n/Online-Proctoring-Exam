from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('verify-id/', views.verify_id_view, name='verify_id'),
    path('verify-face/', views.verify_face_view, name='verify_face'),
    path('profile/', views.profile_view, name='profile'),
    path('verification-history/', views.verification_history_view, name='verification_history'),
]
