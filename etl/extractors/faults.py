"""Extract FaultData from Geotab and load as FaultCode nodes."""

from datetime import datetime, timedelta

FAULT_MERGE = """
UNWIND $batch AS row
MERGE (f:FaultCode {id: row.id})
SET f.code = row.code,
    f.description = row.description,
    f.severity = row.severity,
    f.dateTime = row.dateTime,
    f.source = row.source
"""

REPORTED_FAULT = """
UNWIND $batch AS row
MATCH (v:Vehicle {id: row.vehicleId})
MATCH (f:FaultCode {id: row.id})
MERGE (v)-[:REPORTED_FAULT]->(f)
"""


def _to_str(val):
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.isoformat()
    return str(val)


def _transform(fault):
    device = fault.get("device", {}) or {}
    diagnostic = fault.get("diagnostic", {}) or {}
    controller = fault.get("controller", {}) or {}

    return {
        "id": fault.get("id", ""),
        "code": fault.get("code") or diagnostic.get("code", ""),
        "description": diagnostic.get("name", ""),
        "severity": fault.get("severity", ""),
        "dateTime": _to_str(fault.get("dateTime")),
        "source": controller.get("name", fault.get("source", "")),
        "vehicleId": device.get("id", ""),
    }


def extract_faults(geotab, loader, days_back=30):
    from_date = datetime.utcnow() - timedelta(days=days_back)
    print(f"  Fetching fault data since {from_date.date()}...")
    faults = geotab.get("FaultData", search={"fromDate": from_date.isoformat()})
    rows = [_transform(f) for f in faults]

    count = loader.batch_load(FAULT_MERGE, rows)
    print(f"  Loaded {count} FaultCode nodes.")

    # Link to vehicles
    vehicle_rows = [r for r in rows if r["vehicleId"]]
    loader.batch_load(REPORTED_FAULT, vehicle_rows)
    print("  Created REPORTED_FAULT relationships.")

    return count
