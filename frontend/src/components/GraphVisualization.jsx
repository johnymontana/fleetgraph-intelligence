import { useEffect, useRef } from 'react'

const NODE_COLORS = {
  Vehicle: '#3b82f6',    // blue
  Driver: '#22c55e',     // green
  Trip: '#f97316',       // orange
  Zone: '#a855f7',       // purple
  SafetyEvent: '#ef4444', // red
  FaultCode: '#eab308',  // yellow
}

const DEFAULT_CYPHER = 'MATCH (n)-[r]->(m) RETURN * LIMIT 50'

export default function GraphVisualization({ cypher, neo4jConfig }) {
  const containerRef = useRef(null)
  const visRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current || !neo4jConfig) return

    // Dynamic import to avoid SSR issues
    import('neovis.js').then(({ default: NeoVis }) => {
      const config = {
        containerId: containerRef.current.id,
        neo4j: {
          serverUrl: neo4jConfig.uri.replace('neo4j+s://', 'bolt+s://'),
          serverUser: neo4jConfig.username,
          serverPassword: neo4jConfig.password,
        },
        labels: Object.fromEntries(
          Object.entries(NODE_COLORS).map(([label, color]) => [
            label,
            {
              label: 'name',
              color: color,
              font: { color: '#ffffff', size: 12 },
            },
          ])
        ),
        relationships: {
          DRIVES: { color: '#6b7280' },
          TOOK_TRIP: { color: '#6b7280' },
          VEHICLE_ON_TRIP: { color: '#6b7280' },
          PASSES_THROUGH: { color: '#6b7280' },
          HAD_EVENT: { color: '#ef4444' },
          REPORTED_FAULT: { color: '#eab308' },
          NEAR_ZONE: { color: '#a855f7' },
        },
        initialCypher: cypher || DEFAULT_CYPHER,
      }

      if (visRef.current) {
        visRef.current.clearNetwork()
      }

      visRef.current = new NeoVis(config)
      visRef.current.render()
    })
  }, [cypher, neo4jConfig])

  if (!neo4jConfig) {
    return (
      <div className="flex items-center justify-center h-full text-gray-500">
        <p className="text-sm">
          Configure NEO4J connection in .env to enable graph visualization
        </p>
      </div>
    )
  }

  return (
    <div
      id="graph-viz"
      ref={containerRef}
      className="w-full h-full bg-gray-900 rounded-lg"
    />
  )
}
