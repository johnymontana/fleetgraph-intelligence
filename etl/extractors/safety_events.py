"""Extract ExceptionEvent data from Geotab and load as SafetyEvent nodes."""

from datetime import datetime, timedelta

SAFETY_EVENT_MERGE = """
UNWIND $batch AS row
MERGE (e:SafetyEvent {id: row.id})
SET e.type = row.type,
    e.severity = row.severity,
    e.dateTime = row.dateTime,
    e.speed = row.speed,
    e.latitude = row.latitude,
    e.longitude = row.longitude
"""

# Link safety events to trips by matching device and time overlap
HAD_EVENT = """
UNWIND $batch AS row
MATCH (e:SafetyEvent {id: row.id})
MATCH (v:Vehicle {id: row.vehicleId})-[:VEHICLE_ON_TRIP]->(t:Trip)
WHERE t.startTime <= row.dateTime AND t.endTime >= row.dateTime
MERGE (t)-[:HAD_EVENT]->(e)
"""

# Link safety events to nearby zones
NEAR_ZONE = """
MATCH (e:SafetyEvent), (z:Zone)
WHERE e.latitude IS NOT NULL AND z.centroidLat IS NOT NULL
  AND point.distance(
    point({latitude: e.latitude, longitude: e.longitude}),
    point({latitude: z.centroidLat, longitude: z.centroidLon})
  ) < 2000
MERGE (e)-[:NEAR_ZONE]->(z)
"""


def _to_str(val):
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.isoformat()
    return str(val)


def _transform(event):
    device = event.get("device", {}) or {}
    rule = event.get("rule", {}) or {}
    location = event.get("location", {}) or {}

    return {
        "id": event.get("id", ""),
        "type": rule.get("name", rule.get("id", "")),
        "severity": event.get("severity", ""),
        "dateTime": _to_str(event.get("activeFrom", event.get("dateTime"))),
        "speed": event.get("speed", None),
        "latitude": location.get("y", location.get("latitude")),
        "longitude": location.get("x", location.get("longitude")),
        "vehicleId": device.get("id", ""),
    }


def extract_safety_events(geotab, loader, days_back=30):
    from_date = datetime.utcnow() - timedelta(days=days_back)
    print(f"  Fetching exception events since {from_date.date()}...")
    events = geotab.get("ExceptionEvent", search={"fromDate": from_date.isoformat()})
    rows = [_transform(e) for e in events]

    count = loader.batch_load(SAFETY_EVENT_MERGE, rows)
    print(f"  Loaded {count} SafetyEvent nodes.")

    # Link to trips
    vehicle_rows = [r for r in rows if r["vehicleId"]]
    loader.batch_load(HAD_EVENT, vehicle_rows)
    print("  Created HAD_EVENT relationships.")

    # Link to nearby zones
    print("  Computing NEAR_ZONE (event ↔ zone proximity)...")
    loader.run_query(NEAR_ZONE)
    print("  Created NEAR_ZONE relationships.")

    return count
