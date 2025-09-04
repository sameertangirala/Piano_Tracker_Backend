from rest_framework import serializers
from .models import PracticeLog

class PracticeLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = PracticeLog
        fields = ["id", "user", "date", "piece_name", "duration"]
        read_only_fields = ["user"]
