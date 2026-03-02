"""Extract Trip data from Geotab and load as Trip nodes with relationships."""

from datetime import datetime, timedelta

# Create Trip nodes
TRIP_MERGE = """
UNWIND $batch AS row
MERGE (t:Trip {id: row.id})
SET t.startTime = row.startTime,
    t.endTime = row.endTime,
    t.distance = row.distance,
    t.duration = row.duration,
    t.maxSpeed = row.maxSpeed,
    t.averageSpeed = row.averageSpeed,
    t.startLat = row.startLat,
    t.startLon = row.startLon,
    t.endLat = row.endLat,
    t.endLon = row.endLon
"""

# Link Trip to Vehicle
VEHICLE_ON_TRIP = """
UNWIND $batch AS row
MATCH (v:Vehicle {id: row.vehicleId})
MATCH (t:Trip {id: row.id})
MERGE (v)-[:VEHICLE_ON_TRIP]->(t)
"""

# Link Trip to Driver
TOOK_TRIP = """
UNWIND $batch AS row
MATCH (d:Driver {id: row.driverId})
MATCH (t:Trip {id: row.id})
MERGE (d)-[:TOOK_TRIP]->(t)
"""

# Derive DRIVES relationship from trips
DRIVES = """
UNWIND $batch AS row
MATCH (d:Driver {id: row.driverId})
MATCH (v:Vehicle {id: row.vehicleId})
MERGE (d)-[:DRIVES]->(v)
"""

# Link trips to zones by proximity of start/end points to zone centroids
PASSES_THROUGH = """
MATCH (t:Trip), (z:Zone)
WHERE z.centroidLat IS NOT NULL AND t.startLat IS NOT NULL
  AND (
    point.distance(
      point({latitude: t.startLat, longitude: t.startLon}),
      point({latitude: z.centroidLat, longitude: z.centroidLon})
    ) < 1000
    OR point.distance(
      point({latitude: t.endLat, longitude: t.endLon}),
      point({latitude: z.centroidLat, longitude: z.centroidLon})
    ) < 1000
  )
MERGE (t)-[:PASSES_THROUGH]->(z)
"""


def _to_str(val):
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.isoformat()
    return str(val)


def _coord(point, axis):
    if not point:
        return None
    if isinstance(point, dict):
        if axis == "lat":
            return point.get("y", point.get("latitude"))
        return point.get("x", point.get("longitude"))
    return None


def _transform(trip):
    device = trip.get("device", {}) or {}
    driver = trip.get("driver", {}) or {}
    return {
        "id": trip.get("id", ""),
        "startTime": _to_str(trip.get("start", trip.get("startDateTime"))),
        "endTime": _to_str(trip.get("stop", trip.get("stopDateTime"))),
        "distance": trip.get("distance", 0),
        "duration": trip.get("drivingDuration", ""),
        "maxSpeed": trip.get("speedRange", 0),
        "averageSpeed": trip.get("averageSpeed", 0),
        "startLat": _coord(trip.get("startPoint"), "lat"),
        "startLon": _coord(trip.get("startPoint"), "lon"),
        "endLat": _coord(trip.get("stopPoint", trip.get("endPoint")), "lat"),
        "endLon": _coord(trip.get("stopPoint", trip.get("endPoint")), "lon"),
        "vehicleId": device.get("id", ""),
        "driverId": driver.get("id", ""),
    }


def extract_trips(geotab, loader, days_back=30):
    from_date = datetime.utcnow() - timedelta(days=days_back)
    print(f"  Fetching trips since {from_date.date()}...")
    trips = geotab.get("Trip", search={"fromDate": from_date.isoformat()})
    rows = [_transform(t) for t in trips]

    count = loader.batch_load(TRIP_MERGE, rows)
    print(f"  Loaded {count} Trip nodes.")

    # Create relationships
    vehicle_rows = [r for r in rows if r["vehicleId"]]
    loader.batch_load(VEHICLE_ON_TRIP, vehicle_rows)
    print(f"  Created VEHICLE_ON_TRIP relationships.")

    driver_rows = [r for r in rows if r["driverId"]]
    loader.batch_load(TOOK_TRIP, driver_rows)
    print(f"  Created TOOK_TRIP relationships.")

    # Derive DRIVES from unique driver-vehicle pairs
    seen = set()
    drives_rows = []
    for r in rows:
        key = (r["driverId"], r["vehicleId"])
        if r["driverId"] and r["vehicleId"] and key not in seen:
            seen.add(key)
            drives_rows.append(r)
    loader.batch_load(DRIVES, drives_rows)
    print(f"  Created {len(drives_rows)} DRIVES relationships.")

    # PASSES_THROUGH by proximity
    print("  Computing PASSES_THROUGH (trip ↔ zone proximity)...")
    loader.run_query(PASSES_THROUGH)
    print("  Created PASSES_THROUGH relationships.")

    return count
