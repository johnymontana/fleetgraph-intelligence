import { useState } from 'react'
import ChatPanel from './components/ChatPanel'
import GraphVisualization from './components/GraphVisualization'
import { useChat } from './hooks/useChat'

// Set these to enable the graph visualization panel.
// When null, only the chat panel is shown.
const NEO4J_CONFIG = import.meta.env.VITE_NEO4J_URI
  ? {
      uri: import.meta.env.VITE_NEO4J_URI,
      username: import.meta.env.VITE_NEO4J_USERNAME || 'neo4j',
      password: import.meta.env.VITE_NEO4J_PASSWORD || '',
    }
  : null

export default function App() {
  const { messages, loading, currentCypher, sendMessage } = useChat()
  const [showGraph, setShowGraph] = useState(false)

  return (
    <div className="h-screen flex flex-col bg-gray-950 text-gray-100">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-3 border-b border-gray-800 shrink-0">
        <div className="flex items-center gap-3">
          <span className="text-2xl">&#x1F69A;</span>
          <h1 className="text-lg font-semibold">FleetGraph Intelligence</h1>
          <span className="text-xs text-gray-500 hidden sm:inline">
            Conversational Fleet Knowledge Graph
          </span>
        </div>
        {NEO4J_CONFIG && (
          <button
            onClick={() => setShowGraph(!showGraph)}
            className={`text-sm px-3 py-1.5 rounded-lg border transition cursor-pointer ${
              showGraph
                ? 'bg-blue-600 border-blue-500 text-white'
                : 'bg-gray-800 border-gray-700 text-gray-400 hover:text-white'
            }`}
          >
            {showGraph ? 'Hide Graph' : 'Show Graph'}
          </button>
        )}
      </header>

      {/* Main content */}
      <div className="flex flex-1 overflow-hidden">
        {/* Chat panel */}
        <div className={`${showGraph ? 'w-1/2' : 'w-full'} flex flex-col transition-all`}>
          <ChatPanel messages={messages} loading={loading} onSend={sendMessage} />
        </div>

        {/* Graph panel */}
        {showGraph && NEO4J_CONFIG && (
          <div className="w-1/2 border-l border-gray-800 p-2">
            <GraphVisualization
              cypher={currentCypher}
              neo4jConfig={NEO4J_CONFIG}
            />
          </div>
        )}
      </div>
    </div>
  )
}
