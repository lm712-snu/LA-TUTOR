// frontend/services/chatService.ts
import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ChatService {
  private apiKey: string | null = null

  setApiKey(key: string) {
    this.apiKey = key
  }

  async streamMessage(
    message: string,
    sessionId: string | null,
    onChunk: (chunk: any) => void
  ) {
    const response = await fetch(`${API_BASE_URL}/api/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-API-Key': this.apiKey || '',
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
      }),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body?.getReader()
    const decoder = new TextDecoder()

    while (reader) {
      const { done, value } = await reader.read()
      if (done) break

      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') return
          
          try {
            const parsed = JSON.parse(data)
            onChunk(parsed)
          } catch (e) {
            console.error('Failed to parse chunk:', e)
          }
        }
      }
    }
  }

  async sendMessage(message: string, sessionId: string | null) {
    const response = await axios.post(
      `${API_BASE_URL}/api/chat`,
      {
        message,
        session_id: sessionId,
      },
      {
        headers: {
          'X-API-Key': this.apiKey || '',
        },
      }
    )
    return response.data
  }
}

export const chatService = new ChatService()