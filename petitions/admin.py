# petitions/admin.py
from django.contrib import admin
from .models import Petition, Signature


@admin.register(Petition)
class PetitionAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "signatures_count", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "text")


@admin.register(Signature)
class SignatureAdmin(admin.ModelAdmin):
    list_display = ("id", "petition", "user", "full_name", "email", "created_at")
    search_fields = ("full_name", "email", "user__username")
