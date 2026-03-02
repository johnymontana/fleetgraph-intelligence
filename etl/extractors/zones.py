"""Extract Zone data from Geotab and load as Zone nodes."""

ZONE_MERGE = """
UNWIND $batch AS row
MERGE (z:Zone {id: row.id})
SET z.name = row.name,
    z.type = row.type,
    z.centroidLat = row.centroidLat,
    z.centroidLon = row.centroidLon,
    z.comment = row.comment
"""


def _centroid(points):
    """Compute centroid from a list of coordinate dicts."""
    if not points:
        return 0.0, 0.0
    lats = [p.get("y", p.get("latitude", 0)) for p in points]
    lons = [p.get("x", p.get("longitude", 0)) for p in points]
    return sum(lats) / len(lats), sum(lons) / len(lons)


def _transform(zone):
    points = zone.get("points", [])
    lat, lon = _centroid(points)
    zone_types = zone.get("zoneTypes", [])
    zone_type = zone_types[0] if zone_types else ""
    if isinstance(zone_type, dict):
        zone_type = zone_type.get("id", "")
    return {
        "id": zone.get("id", ""),
        "name": zone.get("name", ""),
        "type": str(zone_type),
        "centroidLat": lat,
        "centroidLon": lon,
        "comment": zone.get("comment", ""),
    }


def extract_zones(geotab, loader):
    print("  Fetching zones from Geotab...")
    zones = geotab.get("Zone")
    rows = [_transform(z) for z in zones]
    count = loader.batch_load(ZONE_MERGE, rows)
    print(f"  Loaded {count} Zone nodes.")
    return count
