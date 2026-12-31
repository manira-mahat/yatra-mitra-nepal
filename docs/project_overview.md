# YatraMitra Nepal Project Overview

## 1. Introduction

YatraMitra Nepal is a mobile trekking companion and trip planning application
for users in Nepal. It enables travelers to explore destinations, study trekking
routes, prepare day-wise itineraries, estimate budgets, publish travel plans,
discover compatible plans, coordinate join requests, and leave eligible reviews.

## 2. Problem Statement

Travelers have difficulty finding suitable companions, constructing practical
daily itineraries, estimating costs, and discovering people travelling to the
same destination on compatible dates. YatraMitra Nepal addresses these needs
through route information, itinerary management, NPR budget estimates,
compatible travel-plan discovery, and organizer-controlled join requests.

## 3. Objectives

- Explore destinations and trekking routes.
- Plan itineraries by day and calculate expenses.
- Publish and discover travel plans.
- Match users to plans using the exact weighted compatibility model.
- Manage join requests, participants, trip states, and eligible reviews.
- Provide database-backed notifications.
- Give administrators moderation and reporting tools through Django Admin.

## 4. Scope

### Included

- Traveler registration, login, logout, profile, and trekking preferences.
- Destination search and filtering.
- Route and route-stop viewing.
- Itinerary CRUD and stop-order suggestions.
- Transportation, accommodation, food, permit, guide/porter, and miscellaneous
  expense estimates.
- Travel-plan publication and capacity management.
- Weighted companion matching.
- Join-request lifecycle and trip membership.
- Completed-trip reviews.
- Database notifications.
- Django staff/superuser administration.

### Excluded

- Artificial intelligence or machine learning.
- Chat.
- Live GPS.
- Online payments.
- Hotel or flight booking.
- General social networking.
- Microservices or Docker.
- External databases or unnecessary external services.

## 5. Roles

### Traveler/User

Every registered normal user has the same role. A traveler can organize a trip
but does not receive a separate organizer account role.

### Administrator

Staff and superusers manage users, destinations, routes, travel plans, reports,
review moderation, and system statistics in Django Admin.

## 6. Functional Requirements

1. Authentication and profile management.
2. Destination exploration and filtering.
3. Route and ordered-stop viewing.
4. Day-wise itinerary management.
5. Budget calculation in NPR.
6. Travel-plan creation, editing, publication, closure, and cancellation.
7. Weighted companion matching.
8. Join, accept, reject, and cancel request operations.
9. Confirmed participant and trip-history views.
10. Eligible review submission.
11. Read/unread notification management.
12. Administrative moderation.

## 7. Non-Functional Requirements

- Medium academic application complexity with meaningful server-side rules.
- Responsive Android mobile UI.
- REST/JSON communication.
- Token-based authentication.
- SQLite consistency and referential integrity.
- Loading, success, empty, and error states.
- Ownership validation and role-based permissions.
- Testable API and application logic.
- Clear documentation and setup reproducibility.

## 8. Primary Use Cases

```mermaid
flowchart LR
  Traveler((Traveler))
  Organizer((Organizer))
  Administrator((Administrator))
  Auth[Register, login, profile]
  Explore[Explore destinations and routes]
  Plan[Create itinerary and budget]
  Publish[Publish and manage travel plans]
  Match[Find matching plans]
  Join[Send, cancel, accept, or reject requests]
  Review[Submit eligible reviews]
  Notify[Manage notifications]
  Admin[Manage users, destinations, routes, reports, and reviews]

  Traveler --> Auth
  Traveler --> Explore
  Traveler --> Plan
  Traveler --> Publish
  Traveler --> Match
  Traveler --> Join
  Traveler --> Review
  Traveler --> Notify
  Organizer --> Join
  Organizer --> Publish
  Administrator --> Admin
```

## 9. Data Flow Overview

```mermaid
flowchart LR
  Traveler[Traveler] -->|HTTPS JSON| Mobile[Flutter UI]
  Mobile -->|Dio| Provider[ChangeNotifier Provider]
  Provider -->|Repository| API[API Provider]
  API -->|DRF| Backend[Django REST Backend]
  Backend -->|Django ORM| DB[(SQLite)]
  Admin[Administrator] -->|Browser| DjangoAdmin[Django Admin]
  DjangoAdmin --> Backend
```
