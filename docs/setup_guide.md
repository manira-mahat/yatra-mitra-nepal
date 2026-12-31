# YatraMitra Nepal Setup Guide

## 1. Prerequisites

- Python 3.9 or newer
- Django 4.2
- Django REST Framework 3.16
- Flutter stable SDK 3.35.4 through FVM
- Dart SDK bundled with Flutter
- Android Emulator or physical Android device
- SQLite (file-based, no separate database server)
- Git for source control

## 2. Repository Layout

```text
YatraMitra/
├── mobile_app/
├── backend/
├── docs/
└── README.md
```

## 3. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

The SQLite database must remain at `backend/db.sqlite3`.

## 4. Flutter Setup

```bash
cd mobile_app
fvm flutter pub get
fvm flutter run
```

The single base URL configuration file will define:

- Android emulator: `http://10.0.2.2:8000/api`
- Physical device: `http://<LAN-IP>:8000/api`

No public service exposure is required.

## 5. Verification Commands

Backend:

```bash
cd backend
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py test
```

Flutter:

```bash
cd mobile_app
fvm flutter pub get
fvm flutter analyze
fvm flutter test
```

## 6. Current Status

The Django backend and Flutter foundation/feature integrations are implemented.
