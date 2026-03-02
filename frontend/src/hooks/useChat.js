import { useState, useCallback } from 'react'

export function useChat() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [currentCypher, setCurrentCypher] = useState(null)

  const sendMessage = useCallback(async (text) => {
    const userMsg = { role: 'user', content: text }
    setMessages((prev) => [...prev, userMsg])
    setLoading(true)
    setCurrentCypher(null)

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      })

      if (!res.ok) {
        throw new Error(`API error: ${res.status}`)
      }

      const data = await res.json()
      const assistantMsg = {
        role: 'assistant',
        content: data.response,
        cypher: data.cypher || null,
      }
      setMessages((prev) => [...prev, assistantMsg])

      if (data.cypher) {
        setCurrentCypher(data.cypher)
      }
    } catch (err) {
      const errorMsg = {
        role: 'assistant',
        content: `Error: ${err.message}. Make sure the API server is running.`,
      }
      setMessages((prev) => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }, [])

  return { messages, loading, currentCypher, sendMessage }
}
