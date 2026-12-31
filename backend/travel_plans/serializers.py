from rest_framework import serializers

from .models import TravelPlan


class TravelPlanSerializer(serializers.ModelSerializer):
    available_spaces = serializers.IntegerField(read_only=True)

    class Meta:
        model = TravelPlan
        fields = [
            'id', 'organizer', 'destination', 'itinerary', 'start_date',
            'end_date', 'estimated_budget_per_person',
            'required_trekking_experience', 'maximum_participants',
            'current_participants', 'available_spaces', 'description',
            'publication_status', 'trip_status',
        ]
        read_only_fields = [
            'id', 'organizer', 'current_participants', 'available_spaces',
        ]

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        itinerary = attrs.get('itinerary', getattr(self.instance, 'itinerary', None))
        destination = attrs.get('destination', getattr(self.instance, 'destination', None))
        maximum = attrs.get(
            'maximum_participants',
            getattr(self.instance, 'maximum_participants', None),
        )
        if start and end and start > end:
            raise serializers.ValidationError({'end_date': 'End date must not precede start date.'})
        if maximum is not None and maximum < 1:
            raise serializers.ValidationError({'maximum_participants': 'At least one participant is required.'})
        if itinerary:
            if itinerary.owner_id != self.context['request'].user.id:
                raise serializers.ValidationError({'itinerary': 'Itinerary must belong to the organizer.'})
            if destination and itinerary.destination_id != destination.id:
                raise serializers.ValidationError({'destination': 'Destination must match itinerary.'})
        return attrs
