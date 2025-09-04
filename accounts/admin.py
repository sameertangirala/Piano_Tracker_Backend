from django.contrib import admin
from .models import PracticeLog

@admin.register(PracticeLog)
class PracticeLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "piece_name", "duration")
    list_filter = ("user", "date")
    search_fields = ("piece_name", "user__username")
