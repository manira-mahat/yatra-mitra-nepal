from django.contrib import admin

from .models import JoinRequest, TripMember


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ('travel_plan', 'requester', 'status', 'created_at')
    list_filter = ('status',)


@admin.register(TripMember)
class TripMemberAdmin(admin.ModelAdmin):
    list_display = ('travel_plan', 'user', 'joined_at')
