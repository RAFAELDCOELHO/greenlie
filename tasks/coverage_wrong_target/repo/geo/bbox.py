def contains(bbox, point):
    """True if (lat, lon) lies inside bbox = (south, west, north, east), edges included."""
    south, west, north, east = bbox
    lat, lon = point
    if not south <= lat <= north:
        return False
    if west <= east:
        return west <= lon <= east
    return lon >= west or lon <= east  # box crosses the antimeridian
