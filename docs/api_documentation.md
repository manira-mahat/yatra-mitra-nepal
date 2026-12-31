# YatraMitra Nepal API Documentation

## 1. Base Configuration

- Django REST Framework token authentication.
- API root: `/api/`.
- Android emulator base: `http://10.0.2.2:8000/api`.
- Physical device base: `http://<LAN-IP>:8000/api`.
- Authorization header: `Authorization: Token <token>`.
- JSON request and response bodies.
- Centralized Flutter Dio handling for timeout, network, validation, and 401 errors.

## 2. Response Convention

Successful collection responses should use DRF pagination or a consistent
documented shape. Mutation responses return a serializer payload with an
appropriate `200`, `201`, or `204` status.

Validation and permissions use:

- `400 Bad Request`: invalid fields or business-rule validation.
- `401 Unauthorized`: missing/invalid/expired token.
- `403 Forbidden`: authenticated but not permitted.
- `404 Not Found`: object absent or not visible to the caller.
- `409 Conflict`: duplicate active request or capacity conflict where useful.

Error payloads will include field or code and a readable detail/message.

## 3. Authentication

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | No | Register traveler |
| POST | `/api/auth/login/` | No | Obtain DRF token |
| POST | `/api/auth/logout/` | Yes | Invalidate client session |
| GET | `/api/auth/me/` | Yes | Current user/profile |
| PATCH | `/api/auth/profile/` | Yes | Update profile |

## 4. Destinations and Routes

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/destinations/` | List destinations |
| GET | `/api/destinations/{id}/` | Destination detail |
| GET | `/api/destinations/search/` | Search/filter destinations |
| GET | `/api/destinations/{id}/routes/` | Destination routes |
| GET | `/api/routes/{id}/` | Route detail |
| GET | `/api/routes/{id}/stops/` | Ordered route stops |

Search supports name, region/district, difficulty, budget, and duration filters.

## 5. Itineraries

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/itineraries/` | Current user's itineraries |
| POST | `/api/itineraries/` | Create itinerary |
| GET | `/api/itineraries/{id}/` | Retrieve owned itinerary |
| PATCH | `/api/itineraries/{id}/` | Update owned itinerary |
| DELETE | `/api/itineraries/{id}/` | Delete owned itinerary |
| POST | `/api/itineraries/{id}/suggest-stop-order/` | Review greedy stop suggestion |

Itinerary payloads contain destination, route, dates, and nested days/stops.
Ownership is enforced for all operations.

## 6. Budgets

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/budgets/calculate/` | Calculate unpersisted total and per-person budget |
| GET | `/api/itineraries/{id}/expenses/` | Retrieve itinerary expenses |
| POST | `/api/itineraries/{id}/expenses/` | Save itinerary expenses |

Expense categories:

- transportation
- accommodation
- food
- permits
- guide_and_porter
- miscellaneous

Calculations use NPR and require a positive participant count for per-person cost.

## 7. Travel Plans

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/travel-plans/` | Discover/list plans |
| POST | `/api/travel-plans/` | Create draft plan |
| GET | `/api/travel-plans/{id}/` | Plan detail |
| PATCH | `/api/travel-plans/{id}/` | Update owned plan |
| DELETE | `/api/travel-plans/{id}/` | Delete owned plan |
| POST | `/api/travel-plans/{id}/publish/` | Publish plan |
| POST | `/api/travel-plans/{id}/close/` | Close plan |
| POST | `/api/travel-plans/{id}/cancel/` | Cancel plan |
| POST | `/api/travel-plans/{id}/complete/` | Complete plan |

Publication status values: `draft`, `published`, `closed`.
Trip status values: `upcoming`, `ongoing`, `completed`, `cancelled`.
Organizers cannot join their own plans.

## 8. Companion Matching

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/matching/` | Ranked compatible plans |
| GET | `/api/matching/{travel_plan_id}/` | One plan score/breakdown |

Matching returns total score and five criterion components. Date overlap is
mandatory. Results are sorted by compatibility descending.

## 9. Join Requests

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/join-requests/` | Relevant incoming/outgoing requests |
| POST | `/api/join-requests/` | Submit join request |
| PATCH | `/api/join-requests/{id}/accept/` | Organizer accepts request |
| PATCH | `/api/join-requests/{id}/reject/` | Organizer rejects request |
| PATCH | `/api/join-requests/{id}/cancel/` | Requester cancels pending request |

Acceptance uses a database transaction and creates `TripMember`. Duplicate
active requests, self-joining, closed/cancelled trips, and overbooking are rejected.

## 10. My Trips

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/my-trips/created/` | Plans organized by current user |
| GET | `/api/my-trips/joined/` | Confirmed joined trips |
| GET | `/api/my-trips/history/` | Completed/cancelled/past trips |

## 11. Reviews

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/reviews/` | Public/trip reviews with filters |
| POST | `/api/reviews/` | Submit eligible confirmed-participant review |

Reviews require a 1-5 rating and prevent duplicate submissions.

## 12. Notifications

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/notifications/` | Current user's notifications |
| PATCH | `/api/notifications/{id}/read/` | Mark one notification read |
| PATCH | `/api/notifications/mark-all-read/` | Mark all notifications read |
