"""Create Neo4j constraints and indexes for the fleet graph."""

CONSTRAINTS = [
    "CREATE CONSTRAINT vehicle_id IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.id IS UNIQUE",
    "CREATE CONSTRAINT driver_id IF NOT EXISTS FOR (d:Driver) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT trip_id IF NOT EXISTS FOR (t:Trip) REQUIRE t.id IS UNIQUE",
    "CREATE CONSTRAINT zone_id IF NOT EXISTS FOR (z:Zone) REQUIRE z.id IS UNIQUE",
    "CREATE CONSTRAINT safety_event_id IF NOT EXISTS FOR (e:SafetyEvent) REQUIRE e.id IS UNIQUE",
    "CREATE CONSTRAINT fault_code_id IF NOT EXISTS FOR (f:FaultCode) REQUIRE f.id IS UNIQUE",
]


def apply_schema(loader):
    """Apply all constraints and indexes."""
    for constraint in CONSTRAINTS:
        print(f"  Applying: {constraint[:60]}...")
        loader.run_query(constraint)
    print("  Schema constraints applied.")
