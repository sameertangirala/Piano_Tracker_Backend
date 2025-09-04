"""
URL configuration for DjangoProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from accounts.views import register, weekly_logs, delete_user_logs
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.views import PracticeLogListCreateViews

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/signup/", register, name="signup"),
    path("api/login/", TokenObtainPairView.as_view(), name="login"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/logs/", PracticeLogListCreateViews.as_view(), name="practice-logs"),
    path("api/logs/week/", weekly_logs, name="weekly-logs"),
    path("api/logs/delete_all/", delete_user_logs, name="delete-all"),
]
