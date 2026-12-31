from django.core.management.base import BaseCommand

from destinations.models import Destination, RouteStop, TrekkingRoute


DESTINATIONS = [
    ('Annapurna Base Camp', 'A high Himalayan amphitheatre beneath Annapurna peaks.', 'Annapurna, Kaski', 28.5306, 83.8798, 4130, 'challenging', 12, 65000, 'March-May and October-November'),
    ('Mardi Himal', 'A compact ridge trek with close mountain views.', 'Annapurna, Kaski', 28.4871, 83.9134, 4500, 'moderate', 7, 35000, 'March-May and October-November'),
    ('Langtang Valley', 'A cultural valley trek north of Kathmandu.', 'Langtang, Rasuwa', 28.2128, 85.5572, 3870, 'moderate', 8, 40000, 'April-June and September-November'),
    ('Ghorepani Poon Hill', 'A popular rhododendron and sunrise trekking route.', 'Annapurna, Myagdi', 28.3991, 83.6926, 3210, 'moderate', 5, 25000, 'March-May and September-November'),
    ('Everest Base Camp', 'The classic trek to the foot of Mount Everest.', 'Khumbu, Solukhumbu', 27.9881, 86.9250, 5364, 'difficult', 14, 120000, 'March-May and September-November'),
    ('Gosaikunda', 'A sacred alpine lake trek in Langtang National Park.', 'Langtang, Rasuwa', 28.0825, 85.4124, 4380, 'challenging', 7, 38000, 'April-June and September-November'),
]


class Command(BaseCommand):
    help = 'Seed realistic Nepal trekking destinations and routes.'

    def handle(self, *args, **options):
        created_destinations = 0
        created_routes = 0
        created_stops = 0

        for values in DESTINATIONS:
            name, description, region, lat, lon, elevation, difficulty, days, budget, season = values
            destination, created = Destination.objects.get_or_create(
                name=name,
                defaults={
                    'description': description,
                    'district_or_region': region,
                    'latitude': lat,
                    'longitude': lon,
                    'elevation': elevation,
                    'difficulty': difficulty,
                    'estimated_duration': days,
                    'estimated_budget': budget,
                    'best_season': season,
                    'preparation_tips': 'Carry layered clothing, permit documents, and acclimatize gradually.',
                },
            )
            created_destinations += int(created)

            route, route_created = TrekkingRoute.objects.get_or_create(
                destination=destination,
                name=f'{name} Classic Route',
                defaults={
                    'description': f'The standard trekking route to {name}.',
                    'total_distance': max(days * 10, 20),
                    'duration': days,
                    'difficulty': difficulty,
                },
            )
            created_routes += int(route_created)

            stop_specs = [
                ('Trailhead', lat - 0.10, lon - 0.10, max(elevation - 1800, 150)),
                ('Middle Camp', lat - 0.05, lon - 0.05, max(elevation - 900, 300)),
                ('Base or Summit Area', lat, lon, elevation),
            ]
            for sequence, (stop_name, stop_lat, stop_lon, stop_elevation) in enumerate(
                stop_specs,
                start=1,
            ):
                _, stop_created = RouteStop.objects.get_or_create(
                    route=route,
                    sequence=sequence,
                    defaults={
                        'name': stop_name,
                        'latitude': stop_lat,
                        'longitude': stop_lon,
                        'elevation': stop_elevation,
                        'distance_from_previous': 0 if sequence == 1 else 8,
                        'description': f'{stop_name} stop on the {name} route.',
                    },
                )
                created_stops += int(stop_created)

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded: {created_destinations} destinations, '
                f'{created_routes} routes, {created_stops} route stops.'
            )
        )
