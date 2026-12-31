# YatraMitra Nepal Database Design

## 1. Database

YatraMitra Nepal uses SQLite only, accessed through Django ORM and migrations.
The database file is `backend/db.sqlite3`.

## 2. Core Entities

| Model | Purpose |
|---|---|
| `User` | Authentication identity and role permissions |
| `UserProfile` | Name, contact, preferences, experience, and trekking profile |
| `Destination` | Trekking destination metadata |
| `TrekkingRoute` | Route belonging to a destination |
| `RouteStop` | Ordered geographic stop on a route |
| `Itinerary` | User-owned trip itinerary |
| `ItineraryDay` | One day in an itinerary |
| `ItineraryStop` | Stop selected for an itinerary day |
| `Budget` | Aggregate budget for an itinerary |
| `Expense` | Budget category and amount |
| `TravelPlan` | Published or draft trip plan |
| `JoinRequest` | Traveler request for a travel plan |
| `TripMember` | Accepted/confirmed trip participation |
| `Review` | Eligible participant trip review |
| `Notification` | Database notification |
| `Report` | User complaint or report for moderation |

## 3. ER Diagram

```mermaid
erDiagram
  AUTH_USER ||--o| USER_PROFILE : has
  AUTH_USER ||--o{ ITINERARY : owns
  AUTH_USER ||--o{ TRAVEL_PLAN : organizes
  AUTH_USER ||--o{ JOIN_REQUEST : submits
  AUTH_USER ||--o{ TRIP_MEMBER : participates
  AUTH_USER ||--o{ REVIEW : writes
  AUTH_USER ||--o{ NOTIFICATION : receives
  AUTH_USER ||--o{ REPORT : submits

  DESTINATION ||--o{ TREKKING_ROUTE : has
  TREKKING_ROUTE ||--o{ ROUTE_STOP : contains
  DESTINATION ||--o{ ITINERARY : selected_for
  DESTINATION ||--o{ TRAVEL_PLAN : selected_for

  ITINERARY ||--o{ ITINERARY_DAY : contains
  ITINERARY_DAY ||--o{ ITINERARY_STOP : contains
  ITINERARY ||--o| BUDGET : has
  BUDGET ||--o{ EXPENSE : has
  ITINERARY ||--o{ TRAVEL_PLAN : associated_with

  TRAVEL_PLAN ||--o{ JOIN_REQUEST : receives
  TRAVEL_PLAN ||--o{ TRIP_MEMBER : includes
  TRAVEL_PLAN ||--o{ REVIEW : reviewed_for
```

## 4. Key Fields

### UserProfile

- OneToOne relation to Django `User`
- full name, phone, profile image, age, optional gender
- home location
- trekking experience enum
- minimum/maximum preferred budget
- travel style
- bio

### Destination

- unique name
- description and region/district
- latitude/longitude
- elevation
- difficulty
- estimated duration
- estimated budget
- best season
- preparation tips
- image(s)

### TrekkingRoute

- destination ForeignKey
- name, description, distance, duration, difficulty
- unique route name within destination

### RouteStop

- route ForeignKey
- name and coordinates
- elevation and description
- sequence number
- distance from previous stop
- UniqueConstraint `(route, sequence)`

### Itinerary

- owner, destination, route
- start/end dates
- ownership and date validation

### ItineraryDay

- itinerary ForeignKey
- day number
- starting/ending point
- activities
- distance
- accommodation and additional notes
- UniqueConstraint `(itinerary, day_number)`

### TravelPlan

- organizer
- destination
- associated itinerary
- start/end dates
- budget per person
- required experience
- maximum participants
- current participants
- description
- publication status: Draft, Published, Closed
- trip status: Upcoming, Ongoing, Completed, Cancelled

`available_spaces = max_participants - current_participants`.

### JoinRequest

- travel plan
- requester
- status
- timestamps
- UniqueConstraint for one active pending/accepted request per traveler and plan
- rejected/cancelled historical records can remain

### TripMember

- travel plan
- user
- joined timestamp
- UniqueConstraint `(travel_plan, user)`

### Review

- travel plan
- reviewer
- rating 1-5
- feedback
- UniqueConstraint `(travel_plan, reviewer)`

### Notification

- recipient
- title/message
- notification type
- read flag
- timestamps
- optional related object identifiers

## 5. Constraints and Integrity

- Coordinate range validation for latitude and longitude.
- Date validations for itinerary and travel-plan ranges.
- Capacity is never negative or above `max_participants`.
- Public travel plans require valid associated itineraries.
- CheckConstraint for rating between 1 and 5.
- CheckConstraint for elevation/distance values where logically positive.
- ForeignKeys use appropriate cascade or protected deletion.
- `select_for_update()` is required for accept-request capacity transactions.
- Trip membership is created only after successful request acceptance.

## 6. Indexes

Recommended initial indexes:

- destination name and region
- destination difficulty and estimated duration/budget
- travel-plan publication status and trip status
- travel-plan destination and dates
- join-request travel plan/status
- join-request requester/status
- notification recipient/read status
- itinerary owner
