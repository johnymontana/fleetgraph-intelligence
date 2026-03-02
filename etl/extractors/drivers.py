"""Extract User data from Geotab and load as Driver nodes."""

DRIVER_MERGE = """
UNWIND $batch AS row
MERGE (d:Driver {id: row.id})
SET d.name = row.name,
    d.email = row.email,
    d.firstName = row.firstName,
    d.lastName = row.lastName
"""


def _transform(user):
    first = user.get("firstName", "")
    last = user.get("lastName", "")
    return {
        "id": user.get("id", ""),
        "name": f"{first} {last}".strip() or user.get("name", ""),
        "email": user.get("email", ""),
        "firstName": first,
        "lastName": last,
    }


def extract_drivers(geotab, loader):
    print("  Fetching users from Geotab...")
    users = geotab.get("User")
    # Filter to driver-type users (exclude system/admin accounts)
    drivers = [u for u in users if u.get("isDriver", False) or u.get("driverGroups")]
    if not drivers:
        # Fallback: load all non-system users
        drivers = [u for u in users if not u.get("isSystemEntity", False)]
    rows = [_transform(d) for d in drivers]
    count = loader.batch_load(DRIVER_MERGE, rows)
    print(f"  Loaded {count} Driver nodes.")
    return count
