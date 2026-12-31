# YatraMitra Nepal Algorithm Documentation

The project includes exactly three primary algorithms.

## 1. Haversine Distance

### Purpose

Calculate straight-line geographical distance between latitude/longitude points.
It is used for destination and route-stop geographic information only.

### Formula

```text
R = 6371 km
lat1, lat2 in radians
dlat = lat2 - lat1
dlon = lon2 - lon1

a = sin²(dlat/2) + cos(lat1) * cos(lat2) * sin²(dlon/2)
c = 2 * atan2(sqrt(a), sqrt(1-a))
distance = R * c
```

### Pseudocode

```text
function haversine(pointA, pointB):
    validate coordinates
    convert degrees to radians
    calculate a, c
    return 6371 * c
```

### Complexity

- Time: O(1)
- Space: O(1)

This is straight-line distance, not actual trekking trail or travel distance.

### Tests

- Same coordinate returns `0`.
- Known nearby points produce the expected approximate distance.
- Invalid latitude/longitude raises a validation error.
- International and negative longitude values are supported.

## 2. Greedy Nearest Neighbour Stop Ordering

### Purpose

Suggest an efficient order for selected itinerary stops without suggesting
disconnected or impossible route jumps.

### Rules

- Use only stops belonging to the itinerary route.
- Respect the route's predefined connectivity and sequence.
- Start from the user's selected start point.
- Repeatedly choose the nearest valid next stop.
- Present the suggestion for review before saving.

### Pseudocode

```text
function suggest_stop_order(route, selected_stops, start_stop):
    validate selected stops belong to route
    validate start stop and sequence connectivity
    remaining = selected_stops - start_stop
    result = [start_stop]
    current = start_stop

    while remaining is not empty:
        candidate = nearest valid selected stop after current
        if no candidate:
            return invalid/disconnected error
        result.append(candidate)
        remaining.remove(candidate)
        current = candidate

    return result
```

### Complexity

- Time: O(n²) for n selected stops.
- Space: O(n).

The greedy solution does not guarantee a globally shortest route.

### Tests

- Preserves route connectivity.
- Handles single-stop selection.
- Rejects stops from another route.
- Rejects invalid/unreachable next stop.
- Produces the same deterministic result for identical coordinates.

## 3. Weighted Compatibility Scoring

### Exact Weights

| Criterion | Weight |
|---|---:|
| Destination | 30 |
| Travel dates | 30 |
| Budget | 20 |
| Trekking experience | 10 |
| Duration | 10 |

Overall score:

```text
total =
  destination_score * 30 +
  date_score * 30 +
  budget_score * 20 +
  experience_score * 10 +
  duration_score * 10
```

Every criterion score is between `0` and `1`. The total is between `0` and `100`.

### Inputs

- Current user profile and preferences
- Published travel plan
- Plan destination, dates, budget, experience, and duration
- User preferred destination(s), date range, budget range, experience, and duration

### Destination Score

- Same destination: `1.0`
- Different destination: `0.0`

### Date Score

Plans without date overlap are excluded.

For overlapping date ranges:

```text
overlap_days = max(0, min(user_end, plan_end) - max(user_start, plan_start) + 1)
user_range_days
plan_range_days

date_score =
  overlap_days * 2 / (user_range_days + plan_range_days)
```

This overlap coefficient is capped at `1.0`.

### Budget Score

Compare ranges with overlap coefficient:

```text
overlap = max(0, min(user_max, plan_max) - max(user_min, plan_min))
user_span = user_max - user_min
plan_span = plan_max - plan_min

budget_score = (2 * overlap) / (user_span + plan_span)
```

Identical ranges receive `1.0`; disjoint ranges receive `0.0`.

### Experience Compatibility Matrix

The matrix must be documented and implemented server-side. Initial matrix:

| User / Plan | Beginner | Intermediate | Advanced |
|---|---|---|---|
| Beginner | 1.00 | 0.50 | 0.00 |
| Intermediate | 0.75 | 1.00 | 0.75 |
| Advanced | 0.50 | 0.75 | 1.00 |

The plan's required experience is compared against the user's experience.
The exact matrix remains part of the matching contract after implementation.

### Duration Score

Compare preferred and planned duration ranges:

```text
overlap_days =
  max(0,
      min(user_max_duration, plan_max_duration)
      - max(user_min_duration, plan_min_duration)
      + 1)
```

For two integer duration ranges `[min, max]`, use the same interval overlap
coefficient:

```text
overlap_days = max(0, min(user_max, plan_max) - max(user_min, plan_min) + 1)
duration_score =
  (2 * overlap_days) /
  ((user_max-user_min+1) + (plan_max-plan_min+1))
```

Identical or fully overlapping ranges receive `1.0`; disjoint ranges receive `0.0`.

### Pseudocode

```text
function match(current_user, published_plan):
    if no date overlap:
        return excluded
    destination_score = 1 if equal else 0
    date_score = normalized_overlap(...)
    budget_score = normalized_range_overlap(...)
    experience_score = matrix[experience]
    duration_score = normalized_range_overlap(...)
    total = weighted_sum(...)
    return total, criterion_breakdown
```

### Complexity

- Time: O(p), where p is the number of published plans considered.
- Space: O(p) for the returned ranked list.

Sorting: O(p log p).

### Example

A plan with an exact destination and dates, equal budget range, matching
experience, and identical duration would receive `100`.

Each criterion would be `1.0`, and the weighted sum would be:

```text
30 + 30 + 20 + 10 + 10 = 100
```

### Tests

- Exact match returns `100`.
- Disjoint destination returns `0` destination component.
- No date overlap excludes the plan.
- Same experience and identical budget/duration produce full components.
- Returned values remain in `0.0-1.0` per criterion and `0-100` overall.
- Sorting is descending by total score.
