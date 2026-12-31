# YatraMitra Nepal System Architecture

## 1. Architectural Pattern

The application uses a feature-based three-tier architecture:

1. Flutter presentation and state layer.
2. Django REST API/business-rule layer.
3. SQLite persistence layer.

Flutter separation is mandatory:

```text
UI -> ChangeNotifier Provider -> Repository -> API Provider -> Django REST API
```

- API providers execute Dio HTTP operations.
- Repositories perform data access and model transformation.
- ChangeNotifier providers hold feature state and call `notifyListeners()`.
- Widgets render provider state and never call API providers directly.

## 2. Component View

```mermaid
flowchart TB
  subgraph Mobile[Flutter Mobile App]
    UI[Feature Widgets]
    Provider[ChangeNotifier Providers]
    Repository[Feature Repositories]
    APIP[API Providers]
    Storage[Secure Storage]
  end

  subgraph Backend[Django REST Framework]
    Router[URL Router]
    Auth[Token Authentication]
    Views[Views/ViewSets]
    Serializers[Serializers]
    Services[Domain and Algorithm Logic]
    ORM[Django ORM]
  end

  DB[(backend/db.sqlite3)]

  UI --> Provider
  Provider --> Repository
  Repository --> APIP
  APIP --> Router
  Storage --> APIP
  Router --> Auth
  Auth --> Views
  Views --> Serializers
  Serializers --> Services
  Services --> ORM
  ORM --> DB
```

## 3. Backend Module Plan

Initial Django app boundaries should follow domain responsibilities:

- `users`: custom user/profile, registration, login, profile preferences.
- `destinations`: destination, route, and route-stop data.
- `itineraries`: itinerary, itinerary day, itinerary stop.
- `budgets`: budget and expense calculations.
- `travel_plans`: published trip plans and trip lifecycle.
- `matching`: weighted compatibility calculation.
- `join_requests`: join lifecycle and TripMember creation.
- `my_trips`: created/joined/history projections.
- `reviews`: eligibility and rating records.
- `notifications`: database-backed notifications.

This is a domain separation plan, not an instruction to implement microservices.

## 4. Flutter Feature Structure

```text
mobile_app/lib/
├── app/
├── config/
├── const/
├── enum/
├── utils/
├── core/
│   ├── data/
│   ├── model/
│   ├── theme/
│   └── ui/
├── features/
│   ├── auth/
│   ├── destination/
│   ├── itinerary/
│   ├── budget/
│   ├── travel_plan/
│   ├── companion_matching/
│   ├── join_request/
│   ├── my_trips/
│   ├── review/
│   ├── notification/
│   └── profile/
└── services/
```

Each feature requiring API operations will use separate API provider, repository,
model, provider, and widget folders. Shared widgets belong outside feature
folders.

## 5. Navigation

`go_router` will define root, authentication, protected, and feature routes.
The bottom navigation shell contains exactly five destinations:

1. Home
2. Explore
3. Plan
4. Companions
5. Profile

Protected routes require a valid DRF token. Token expiry will be handled by the
central Dio service.

## 6. API Configuration

- Central base URL in one Dart configuration file.
- Android emulator: `http://10.0.2.2:8000/api`.
- Physical devices: Django-accessible LAN IP.
- Token header: `Authorization: Token <token>`.
- Development CORS only; no public exposure.
- Secure token storage through `flutter_secure_storage`.

## 7. State and Error Contract

Feature ChangeNotifiers maintain at minimum:

- idle/loading state
- current data
- success state
- empty state
- error state
- relevant mutation state

Repositories translate API results into typed models. Dio handles network,
timeout, response, authentication, and parsing errors consistently.

## 8. Security and Integrity

- DRF permissions for authenticated and owner-only operations.
- Django staff/superuser permissions for administrative functions.
- Server-side ownership and role validation.
- Database constraints and transactions.
- No organizer self-joining.
- No payment or live-location integration.

## 9. Phase 1 Implementation Plan

The next implementation phase must begin with Django foundation work only:

1. Configure Django settings and SQLite.
2. Create Django app boundaries and URL namespaces.
3. Implement the custom or extended user model and `UserProfile`.
4. Implement DRF token authentication and profile endpoints.
5. Add initial migrations, ownership-aware permissions, and authentication tests.
6. Verify `check`, `makemigrations`, `migrate`, and tests before backend modules
   expand.

Later phases will proceed in this order:

- Phase 3: destination, route, itinerary, budget, plan, matching, join request,
  review, notification APIs and algorithms.
- Phase 4: Django Admin configuration and moderation.
- Phase 5: Flutter foundation, Provider/Dio/navigation/secure storage.
- Phase 6: Feature providers, repositories, models, and API-integrated screens.
- Phase 7: End-to-end integration.
- Phase 8: Full testing, corrections, and final documentation.
