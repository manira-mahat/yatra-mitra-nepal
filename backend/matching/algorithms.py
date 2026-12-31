def date_overlap_score(start_a, end_a, start_b, end_b):
    overlap_start = max(start_a, start_b)
    overlap_end = min(end_a, end_b)
    if overlap_start > overlap_end:
        return 0.0
    overlap = (overlap_end - overlap_start).days + 1
    range_a = (end_a - start_a).days + 1
    range_b = (end_b - start_b).days + 1
    return min(1.0, (2 * overlap) / (range_a + range_b))


def range_overlap_score(min_a, max_a, min_b, max_b):
    overlap = max(0, min(max_a, max_b) - max(min_a, min_b))
    range_a = max_a - min_a
    range_b = max_b - min_b
    if range_a <= 0 or range_b <= 0:
        if min_a == max_a and min_b == max_b:
            return 1.0 if min_a == min_b else 0.0
        if range_a <= 0:
            point = min_a
            if min_b <= point <= max_b:
                return 1.0
            return 0.0
        if range_b <= 0:
            point = min_b
            if min_a <= point <= max_a:
                return 1.0
            return 0.0
        return 0.0
    return min(1.0, (2 * overlap) / (range_a + range_b))


EXPERIENCE_MATRIX = {
    ('beginner', 'beginner'): 1.0,
    ('beginner', 'intermediate'): 0.5,
    ('beginner', 'advanced'): 0.0,
    ('intermediate', 'beginner'): 0.75,
    ('intermediate', 'intermediate'): 1.0,
    ('intermediate', 'advanced'): 0.75,
    ('advanced', 'beginner'): 0.5,
    ('advanced', 'intermediate'): 0.75,
    ('advanced', 'advanced'): 1.0,
}


def compatibility_score(user_profile, plan):
    preferred_destination = getattr(user_profile, 'preferred_destination_id', None)
    destination_score = 1.0 if preferred_destination == plan.destination_id else 0.0

    preferred_start = getattr(user_profile, 'preferred_travel_start', None)
    preferred_end = getattr(user_profile, 'preferred_travel_end', None)
    if preferred_start and preferred_end:
        date_score = date_overlap_score(
            preferred_start,
            preferred_end,
            plan.start_date,
            plan.end_date,
        )
        if date_score <= 0:
            return None
    else:
        overlap_start = max(plan.start_date, plan.itinerary.start_date)
        overlap_end = min(plan.end_date, plan.itinerary.end_date)
        if overlap_start > overlap_end:
            return None
        date_score = date_overlap_score(
            plan.itinerary.start_date,
            plan.itinerary.end_date,
            plan.start_date,
            plan.end_date,
        )
    budget_min = getattr(user_profile, 'preferred_budget_min', 0)
    budget_max = getattr(user_profile, 'preferred_budget_max', 0)
    plan_budget = plan.estimated_budget_per_person
    if budget_max <= 0:
        budget_score = 0.0
    else:
        budget_score = range_overlap_score(
            budget_min,
            budget_max,
            plan_budget,
            plan_budget,
        )

    experience_score = EXPERIENCE_MATRIX.get(
        (
            getattr(user_profile, 'trekking_experience', 'beginner'),
            plan.required_trekking_experience,
        ),
        0.0,
    )

    plan_duration = (plan.end_date - plan.start_date).days + 1
    preferred_duration_min = getattr(user_profile, 'preferred_duration_min', plan_duration)
    preferred_duration_max = getattr(user_profile, 'preferred_duration_max', plan_duration)
    duration_score = range_overlap_score(
        preferred_duration_min,
        preferred_duration_max,
        plan_duration,
        plan_duration,
    )

    breakdown = {
        'destination': destination_score,
        'dates': date_score,
        'budget': budget_score,
        'experience': experience_score,
        'duration': duration_score,
    }
    total = round(
        destination_score * 30
        + date_score * 30
        + budget_score * 20
        + experience_score * 10
        + duration_score * 10,
        2,
    )
    return {'total': total, 'breakdown': breakdown}
