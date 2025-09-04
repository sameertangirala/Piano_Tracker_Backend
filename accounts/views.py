from django.contrib.auth.models import User
from datetime import date, timedelta
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import PracticeLog
from .serializers import PracticeLogSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework import generics, permissions
from .models import PracticeLog
from .serializers import PracticeLogSerializer



from accounts.models import PracticeLog


@api_view(["POST"])
def register(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response({"error": "Missing fields"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

    User.objects.create_user(username=username, password=password)
    return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def weekly_logs(request):
    today = date.today()
    last_week = today - timedelta(days=7)
    logs = PracticeLog.objects.filter(user=request.user, date__gte=last_week, date__lte=today)
    serializer = PracticeLogSerializer(logs, many=True)
    return Response(serializer.data)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_user_logs(request):
    count, _ = PracticeLog.objects.filter(user=request.user).delete()
    return Response({"message": f"Deleted {count} logs."})

class PracticeLogListCreateViews(generics.ListCreateAPIView):
    serializer_class = PracticeLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PracticeLog.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)