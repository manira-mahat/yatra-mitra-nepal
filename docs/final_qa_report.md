# YatraMitra Nepal Final Quality Assurance Report

## Verification Summary

Backend verification:

- `python manage.py check`: passed
- `python manage.py makemigrations --check --dry-run`: no changes detected
- `python manage.py migrate`: no migrations pending
- `python manage.py test`: 30 tests passed

Flutter verification:

- `fvm flutter pub get`: passed
- `fvm flutter analyze`: no issues
- `fvm flutter test`: passed

## Completed Modules

- Token-authenticated user accounts and profiles
- Django destinations, trekking routes and route stops
- Itineraries and itinerary stop-order suggestions
- NPR budgets and expenses
- Travel plans and trip lifecycle controls
- Weighted companion matching
- Join requests and trip membership
- Completed-trip reviews
- Database notifications
- Flutter onboarding, authentication, home, explore, plan, companions and profile foundations

## Architecture Status

Flutter uses Provider/ChangeNotifier only. Feature providers hold state and call
feature repositories. Repositories call API providers. API providers are the only
feature-layer classes that invoke Dio. Widgets do not invoke API providers or Dio.

## Database Status

SQLite remains the sole database at `backend/db.sqlite3`. All generated
migrations are applied.

## Algorithm Status

- Haversine distance: implemented and tested
- Greedy nearest-neighbour route selection: implemented and tested
- Weighted compatibility scoring: implemented and tested

No additional primary algorithms are implemented.

## Remaining Known Issues

- Dedicated Flutter destination-detail, itinerary-edit/delete, my-trips and review
  submission screens remain less complete than the backend APIs.
- Automated Flutter tests currently cover foundation rendering rather than every
  feature workflow.
- A physical Android or iOS device/emulator should be used for final UX verification.
- Flutter secure storage behavior is platform-dependent and should be validated on
  a real device.

## Run Commands

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Flutter:

```bash
cd mobile_app
fvm flutter pub get
fvm flutter run
```

For a physical Android device, set:

```text
--dart-define=API_BASE_URL=http://<LAN-IP>:8000/api
```
