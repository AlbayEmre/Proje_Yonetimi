from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import RegisterView, LogoutView, PasswordResetRequestView, PasswordResetConfirmView # Re-added all views

urlpatterns = [
    # --- Authentication ---
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='register'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # --- Password Reset ---
    path('password-reset/', PasswordResetRequestView.as_view(), name='password_reset_request'), # Uncommented
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'), # Uncommented
]