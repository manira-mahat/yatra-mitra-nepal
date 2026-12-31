import math


def haversine_distance(lat1, lon1, lat2, lon2):
    for latitude in (lat1, lat2):
        if latitude < -90 or latitude > 90:
            raise ValueError('Latitude must be between -90 and 90.')
    for longitude in (lon1, lon2):
        if longitude < -180 or longitude > 180:
            raise ValueError('Longitude must be between -180 and 180.')

    radius = 6371.0
    lat1, lon1, lat2, lon2 = map(
        math.radians,
        (float(lat1), float(lon1), float(lat2), float(lon2)),
    )
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c
