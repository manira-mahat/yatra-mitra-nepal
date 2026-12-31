from destinations.algorithms import haversine_distance


def greedy_stop_order(route, start_stop, selected_stop_ids):
    if not selected_stop_ids:
        return []

    stops_by_id = {
        stop.id: stop
        for stop in route.stops.filter(id__in=selected_stop_ids).order_by('sequence')
    }
    if set(selected_stop_ids) - set(stops_by_id):
        raise ValueError('Selected stop is not on this itinerary route.')

    if start_stop is not None:
        if start_stop.route_id != route.id:
            raise ValueError('Starting stop is not on this itinerary route.')
        if start_stop.id not in stops_by_id:
            raise ValueError('Starting stop must be selected.')

    ordered = []
    remaining = set(selected_stop_ids)

    if start_stop is not None:
        current = start_stop
        ordered.append(current)
        remaining.remove(current.id)
    else:
        current = min(stops_by_id.values(), key=lambda stop: stop.sequence)
        ordered.append(current)
        remaining.remove(current.id)

    while remaining:
        forward_candidates = [
            stops_by_id[stop_id]
            for stop_id in remaining
            if stops_by_id[stop_id].sequence >= current.sequence
        ]
        candidates = forward_candidates or [
            stops_by_id[stop_id]
            for stop_id in remaining
            if stops_by_id[stop_id].sequence == current.sequence
        ]
        if not candidates:
            raise ValueError('Selected stops are disconnected within the route.')

        next_stop = min(
            candidates,
            key=lambda stop: (
                haversine_distance(
                    current.latitude,
                    current.longitude,
                    stop.latitude,
                    stop.longitude,
                ),
                stop.sequence,
            ),
        )
        ordered.append(next_stop)
        remaining.remove(next_stop.id)
        current = next_stop

    return ordered
