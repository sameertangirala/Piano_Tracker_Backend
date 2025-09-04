from django.db import models
from django.contrib.auth.models import User

class PracticeLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="practice_logs")
    date = models.DateField()
    piece_name = models.CharField(max_length=200)
    duration = models.IntegerField(help_text="Duration in minutes")

    def __str__(self):
        return f"{self.user.username} – {self.piece_name} on {self.date} ({self.duration} min)"
