"""FleetGraph Intelligence MCP Server.

Wraps the Neo4j Aura Agent REST API as MCP tools for use with
Claude Desktop, Gemini CLI, or other MCP-compatible AI assistants.
"""

from aura_agent_client import AuraAgentClient
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("FleetGraph Intelligence")
agent = AuraAgentClient()


@mcp.tool()
def fleet_query(question: str) -> str:
    """Ask a natural language question about the fleet knowledge graph.

    The fleet graph contains vehicles, drivers, trips, zones, safety events,
    and fault codes. You can ask about relationships between any of these
    entities. Examples:
    - "How many vehicles are in the fleet?"
    - "Which drivers have the most safety events?"
    - "Show me vehicles with unresolved fault codes"
    - "What trips passed through the downtown zone last week?"
    """
    return agent.query(question)


@mcp.tool()
def fleet_safety_report(time_period: str = "last 7 days") -> str:
    """Generate a fleet safety summary for the specified time period.

    Returns an overview of safety events including counts by type,
    top drivers by incident count, and vehicles involved.

    Args:
        time_period: Human-readable time period like "last 7 days",
                     "this month", or "last 30 days".
    """
    prompt = (
        f"Provide a comprehensive safety report for the fleet for the "
        f"{time_period}. Include: total number of safety events, breakdown "
        f"by event type, top 5 drivers by incident count, and top 5 vehicles "
        f"by incident count. Flag any critical safety concerns."
    )
    return agent.query(prompt)


@mcp.tool()
def fleet_vehicle_status(vehicle_name: str) -> str:
    """Get the current status of a specific vehicle.

    Returns recent trips, assigned driver(s), active fault codes,
    and recent safety events for the specified vehicle.

    Args:
        vehicle_name: The name of the vehicle to look up.
    """
    prompt = (
        f"Give me the full status of vehicle '{vehicle_name}'. Include: "
        f"who drives it, recent trips (last 7 days), any active fault codes, "
        f"and any recent safety events. Summarize the overall health."
    )
    return agent.query(prompt)


@mcp.tool()
def fleet_graph_explore(entity_name: str, entity_type: str = "Vehicle") -> str:
    """Explore all relationships around a specific entity in the fleet graph.

    Returns a description of all connected nodes and relationships
    for the specified entity.

    Args:
        entity_name: The name of the entity to explore.
        entity_type: The type of entity (Vehicle, Driver, Trip, Zone).
    """
    prompt = (
        f"Show me all entities related to the {entity_type} named "
        f"'{entity_name}'. List all connected nodes and the relationships "
        f"between them. Include counts for each relationship type."
    )
    return agent.query(prompt)


if __name__ == "__main__":
    mcp.run()
