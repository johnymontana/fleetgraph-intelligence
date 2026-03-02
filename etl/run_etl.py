"""ETL orchestrator: extract Geotab data and load into Neo4j."""

import sys
import time

from extractors.drivers import extract_drivers
from extractors.faults import extract_faults
from extractors.safety_events import extract_safety_events
from extractors.trips import extract_trips
from extractors.vehicles import extract_vehicles
from extractors.zones import extract_zones
from geotab_client import GeotabClient
from neo4j_loader import Neo4jLoader
from schema import apply_schema


def run():
    start = time.time()
    print("=" * 60)
    print("FleetGraph Intelligence - ETL Pipeline")
    print("=" * 60)

    # Connect to Geotab
    print("\n[1/7] Authenticating with Geotab...")
    geotab = GeotabClient()
    geotab.authenticate()
    print("  Geotab authenticated.")

    # Connect to Neo4j
    print("\n[2/7] Connecting to Neo4j and applying schema...")
    with Neo4jLoader() as loader:
        apply_schema(loader)

        # Step 1: Independent nodes
        print("\n[3/7] Loading Zone nodes...")
        extract_zones(geotab, loader)

        print("\n[4/7] Loading Vehicle nodes...")
        extract_vehicles(geotab, loader)

        # Step 2: Driver nodes
        print("\n[5/7] Loading Driver nodes...")
        extract_drivers(geotab, loader)

        # Step 3: Trips + relationships
        print("\n[6/7] Loading Trips + relationships...")
        extract_trips(geotab, loader)

        # Step 4: Safety events + relationships
        print("\n[7/7] Loading SafetyEvents and FaultCodes...")
        extract_safety_events(geotab, loader)
        extract_faults(geotab, loader)

    elapsed = time.time() - start
    print("\n" + "=" * 60)
    print(f"ETL complete in {elapsed:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        print(f"\nETL failed: {e}", file=sys.stderr)
        sys.exit(1)
