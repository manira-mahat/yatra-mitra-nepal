from rest_framework import serializers

from .models import Destination, RouteStop, TrekkingRoute


class RouteStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteStop
        fields = '__all__'
        read_only_fields = ['id']


class TrekkingRouteSerializer(serializers.ModelSerializer):
    stops = RouteStopSerializer(many=True, read_only=True)

    class Meta:
        model = TrekkingRoute
        fields = [
            'id', 'destination', 'name', 'description',
            'total_distance', 'duration', 'difficulty', 'stops',
        ]
        read_only_fields = ['id']


class DestinationSerializer(serializers.ModelSerializer):
    routes = TrekkingRouteSerializer(many=True, read_only=True)

    class Meta:
        model = Destination
        fields = [
            'id', 'name', 'description', 'district_or_region',
            'latitude', 'longitude', 'elevation', 'difficulty',
            'estimated_duration', 'estimated_budget', 'best_season',
            'preparation_tips', 'image', 'routes',
        ]
        read_only_fields = ['id']
