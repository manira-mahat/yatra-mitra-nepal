from django.contrib import admin

from .models import Itinerary, ItineraryDay, ItineraryStop


class ItineraryDayInline(admin.TabularInline):
    model = ItineraryDay
    extra = 0


@admin.register(Itinerary)
class ItineraryAdmin(admin.ModelAdmin):
    list_display = ('owner', 'destination', 'start_date', 'end_date')
    list_filter = ('destination', 'start_date')
    inlines = [ItineraryDayInline]


@admin.register(ItineraryStop)
class ItineraryStopAdmin(admin.ModelAdmin):
    list_display = ('itinerary_day', 'route_stop', 'sequence')
