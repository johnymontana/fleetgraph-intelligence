import { useState } from 'react'

export default function CypherPanel({ cypher }) {
  const [open, setOpen] = useState(false)

  if (!cypher) return null

  return (
    <div className="mt-3 border-t border-gray-600 pt-2">
      <button
        onClick={() => setOpen(!open)}
        className="text-xs text-gray-400 hover:text-gray-200 flex items-center gap-1 cursor-pointer"
      >
        <span className={`transition-transform ${open ? 'rotate-90' : ''}`}>
          &#9654;
        </span>
        Cypher Query
      </button>
      {open && (
        <pre className="mt-2 p-3 bg-gray-900 rounded-lg text-xs text-green-400 overflow-x-auto whitespace-pre-wrap">
          {cypher}
        </pre>
      )}
    </div>
  )
}
