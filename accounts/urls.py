from rest_framework_simplejwt.views import(TokenObtainPairView,TokenRefreshView,TokenVerifyView)
from django.urls import path
from accounts import views
from rest_framework.authtoken.views import obtain_auth_token
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView


urlpatterns = [
    
    path('auth/register/', views.UserRegistration.as_view(), name='user_registration'),
    path('auth/password/change/', views.password_change, name='password-change'),


    path('',views.UserLogin.as_view(),name='login'),
    path('auth/logout/',views.LogoutView.as_view(),name='logout'),
    # for auth token#
    path('api-token-auth/', obtain_auth_token),

]