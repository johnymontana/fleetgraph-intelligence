# FleetGraph Intelligence

Conversational Fleet Knowledge Graph powered by Neo4j Aura Agent + Geotab API.

FleetGraph Intelligence transforms Geotab fleet telemetry into a living knowledge graph, enabling fleet managers to ask complex, relationship-aware questions in natural language.

## Architecture

```
Geotab API  -->  Python ETL  -->  Neo4j AuraDB  -->  Aura Agent  -->  Web Chat / MCP Server
```

**Four layers:**

| Layer | Technology | What it does |
|-------|-----------|--------------|
| Data Ingestion | Python + mygeotab SDK | Extracts fleet data from Geotab API, transforms into graph format, loads into Neo4j |
| Knowledge Graph | Neo4j AuraDB | Stores vehicles, drivers, trips, zones, safety events, and fault codes as interconnected nodes and relationships |
| Agent | Neo4j Aura Agent | Conversational AI grounded in the knowledge graph using Cypher templates, similarity search, and Text2Cypher |
| Interface | React + FastMCP | Web chat UI with graph visualization, plus MCP server for Claude Desktop integration |

## Graph Data Model

**Nodes:** Vehicle, Driver, Trip, Zone, SafetyEvent, FaultCode

**Relationships:** DRIVES, TOOK_TRIP, VEHICLE_ON_TRIP, PASSES_THROUGH, HAD_EVENT, REPORTED_FAULT, NEAR_ZONE

```
(Driver)-[:DRIVES]->(Vehicle)-[:VEHICLE_ON_TRIP]->(Trip)-[:HAD_EVENT]->(SafetyEvent)
                                                       `-[:PASSES_THROUGH]->(Zone)
        `-[:TOOK_TRIP]->(Trip)
(Vehicle)-[:REPORTED_FAULT]->(FaultCode)
(SafetyEvent)-[:NEAR_ZONE]->(Zone)
```

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Neo4j AuraDB instance
- Geotab demo account
- Neo4j Aura API key (for Agent access)

### 1. Environment Variables

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 2. Run ETL Pipeline

```bash
cd etl
pip install -r requirements.txt
python run_etl.py
```

This extracts data from the Geotab API and loads it into your Neo4j AuraDB instance.

### 3. Configure Aura Agent

In the Neo4j Aura console:
1. Create an Agent pointed at your AuraDB instance
2. Add Cypher template tools (see `etl/schema.py` for the graph schema)
3. Enable Text2Cypher as fallback
4. Enable external access and copy the endpoint URL to your `.env`

### 4. Start the MCP Server (for Claude Desktop)

```bash
cd mcp-server
pip install -r requirements.txt
python server.py
```

Or add to your Claude Desktop MCP config:
```json
{
  "mcpServers": {
    "fleetgraph": {
      "command": "python",
      "args": ["/path/to/mcp-server/server.py"]
    }
  }
}
```

### 5. Start the Web Frontend

```bash
# Terminal 1: API server
cd api
pip install -r requirements.txt
uvicorn main:app --reload

# Terminal 2: Frontend dev server
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

To enable graph visualization, set these in `frontend/.env`:
```
VITE_NEO4J_URI=neo4j+s://xxxx.databases.neo4j.io
VITE_NEO4J_USERNAME=neo4j
VITE_NEO4J_PASSWORD=your-password
```

## Example Questions

- "How many vehicles, drivers, and trips are in the fleet?"
- "Which drivers have the most safety events?"
- "Show me vehicles with unresolved fault codes"
- "What zones have the most trip activity?"
- "Which drivers who frequently exceed speed limits also drive vehicles with fault codes?"
- "Show me all vehicles that visited a specific zone and had safety events"

## MCP Tools

The MCP server exposes 4 tools:

| Tool | Description |
|------|------------|
| `fleet_query` | Ask any natural language question about the fleet |
| `fleet_safety_report` | Generate a safety summary for a time period |
| `fleet_vehicle_status` | Get full status of a specific vehicle |
| `fleet_graph_explore` | Explore relationships around an entity |

## Project Structure

```
fleetgraph-intelligence/
  etl/                    Python ETL pipeline (Geotab -> Neo4j)
  mcp-server/             MCP server wrapping Aura Agent
  api/                    FastAPI backend for web frontend
  frontend/               React + Tailwind chat interface
```

## Built With

- [Neo4j AuraDB](https://neo4j.com/cloud/aura/) - Graph database
- [Neo4j Aura Agent](https://neo4j.com/docs/aura/aura-agent/) - GraphRAG agent platform
- [Geotab MyGeotab API](https://developers.geotab.com/) - Fleet telematics
- [FastMCP](https://gofastmcp.com/) - MCP server framework
- [neovis.js](https://github.com/neo4j-contrib/neovis.js) - Graph visualization
- [React](https://react.dev/) + [Tailwind CSS](https://tailwindcss.com/) - Frontend
