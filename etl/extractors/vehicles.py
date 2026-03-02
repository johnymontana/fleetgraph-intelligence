"""Extract Device data from Geotab and load as Vehicle nodes."""

VEHICLE_MERGE = """
UNWIND $batch AS row
MERGE (v:Vehicle {id: row.id})
SET v.name = row.name,
    v.vin = row.vin,
    v.licensePlate = row.licensePlate,
    v.engineType = row.engineType,
    v.comment = row.comment
"""


def _transform(device):
    return {
        "id": device.get("id", ""),
        "name": device.get("name", ""),
        "vin": device.get("vehicleIdentificationNumber", ""),
        "licensePlate": device.get("licensePlate", ""),
        "engineType": device.get("engineType", ""),
        "comment": device.get("comment", ""),
    }


def extract_vehicles(geotab, loader):
    print("  Fetching devices from Geotab...")
    devices = geotab.get("Device")
    rows = [_transform(d) for d in devices]
    count = loader.batch_load(VEHICLE_MERGE, rows)
    print(f"  Loaded {count} Vehicle nodes.")
    return count
