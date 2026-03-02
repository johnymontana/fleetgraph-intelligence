"""Neo4j batch loading utility."""

import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


class Neo4jLoader:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            os.environ["NEO4J_URI"],
            auth=(
                os.environ.get("NEO4J_USERNAME", "neo4j"),
                os.environ["NEO4J_PASSWORD"],
            ),
        )

    def close(self):
        self.driver.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def run_query(self, cypher, **params):
        """Execute a single Cypher query."""
        with self.driver.session() as session:
            result = session.run(cypher, **params)
            return [record.data() for record in result]

    def batch_load(self, cypher, data, batch_size=500):
        """Load data in batches using UNWIND.

        Args:
            cypher: Cypher query using $batch parameter with UNWIND.
            data: List of dicts to load.
            batch_size: Number of records per batch.

        Returns:
            Total number of records processed.
        """
        total = 0
        for i in range(0, len(data), batch_size):
            batch = data[i : i + batch_size]
            with self.driver.session() as session:
                session.run(cypher, batch=batch)
            total += len(batch)
        return total
