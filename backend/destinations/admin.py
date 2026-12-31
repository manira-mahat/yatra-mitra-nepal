from django.contrib import admin

from .models import Destination, RouteStop, TrekkingRoute


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 0


class TrekkingRouteInline(admin.TabularInline):
    model = TrekkingRoute
    extra = 0


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ('name', 'district_or_region', 'difficulty', 'estimated_budget')
    list_filter = ('difficulty', 'district_or_region')
    search_fields = ('name', 'district_or_region')
    inlines = [TrekkingRouteInline]


@admin.register(TrekkingRoute)
class TrekkingRouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'destination', 'duration', 'difficulty')
    list_filter = ('difficulty', 'destination')
    inlines = [RouteStopInline]
