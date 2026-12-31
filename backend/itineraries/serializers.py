from rest_framework import serializers

from .models import Itinerary, ItineraryDay, ItineraryStop


class ItineraryStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItineraryStop
        fields = ['id', 'route_stop', 'sequence', 'visit_notes']


class ItineraryDaySerializer(serializers.ModelSerializer):
    stops = ItineraryStopSerializer(many=True, required=False)

    class Meta:
        model = ItineraryDay
        fields = [
            'id', 'day_number', 'starting_point', 'ending_point',
            'activities', 'distance', 'accommodation_notes',
            'additional_notes', 'stops',
        ]

    def create(self, validated_data):
        stops = validated_data.pop('stops', [])
        day = super().create(validated_data)
        for stop in stops:
            ItineraryStop.objects.create(itinerary_day=day, **stop)
        return day


class ItinerarySerializer(serializers.ModelSerializer):
    days = ItineraryDaySerializer(many=True, required=False)

    class Meta:
        model = Itinerary
        fields = [
            'id', 'owner', 'destination', 'route', 'start_date',
            'end_date', 'days',
        ]
        read_only_fields = ['id', 'owner']

    def validate(self, attrs):
        destination = attrs.get('destination', getattr(self.instance, 'destination', None))
        route = attrs.get('route', getattr(self.instance, 'route', None))
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if route and destination and route.destination_id != destination.id:
            raise serializers.ValidationError({
                'route': 'Route must belong to the selected destination.'
            })
        if start and end and start > end:
            raise serializers.ValidationError({
                'end_date': 'End date must not precede start date.'
            })
        return attrs

    def create(self, validated_data):
        days = validated_data.pop('days', [])
        itinerary = Itinerary.objects.create(owner=self.context['request'].user, **validated_data)
        for day_data in days:
            stops = day_data.pop('stops', [])
            day = ItineraryDay.objects.create(itinerary=itinerary, **day_data)
            for stop in stops:
                ItineraryStop.objects.create(itinerary_day=day, **stop)
        return itinerary
