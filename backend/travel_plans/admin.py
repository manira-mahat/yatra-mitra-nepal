from django.contrib import admin

from .models import TravelPlan


@admin.register(TravelPlan)
class TravelPlanAdmin(admin.ModelAdmin):
    list_display = (
        'destination', 'organizer', 'publication_status',
        'trip_status', 'maximum_participants', 'current_participants',
    )
    list_filter = ('publication_status', 'trip_status', 'destination')
    search_fields = ('organizer__email', 'destination__name')
