# YatraMitra Nepal Backend

This directory contains the completed Django REST Framework backend foundation.

Runtime layout:

```text
backend/
├── manage.py
├── db.sqlite3
├── config/
├── accounts/
│   └── migrations/
├── destinations/
├── itineraries/
├── budgets/
├── travel_plans/
├── matching/
├── join_requests/
├── reviews/
├── notifications/
└── reports/
```

SQLite remains the only database at `backend/db.sqlite3`. Django migrations and
the Django ORM are the source of schema truth.

## Foundation Status

- Django project package: `config`
- Apps created: `accounts`, `destinations`, `itineraries`, `budgets`,
  `travel_plans`, `matching`, `join_requests`, `reviews`, `notifications`,
  `reports`
- Authentication: DRF token authentication
- Custom user: email-based `accounts.User`
- Profile model: `accounts.UserProfile`
- Initial migration: `accounts/migrations/0001_initial.py`

## Checkpoint 2 Feature Status

- Destinations, trekking routes and ordered route stops
- Itineraries, itinerary days and itinerary stops
- NPR budgets and expense records
- Travel plans, matching, join requests and trip members
- Eligible reviews and database notifications
- Reports and Django Admin registrations
- Haversine, greedy stop ordering and weighted compatibility algorithms

## Authentication Endpoints

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/me/`
- `PATCH /api/auth/profile/`

## Verification Commands

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
```

## Quality Status

The final backend verification currently passes Django checks, migration
drift checks and 30 automated tests.
