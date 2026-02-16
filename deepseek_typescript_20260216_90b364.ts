// frontend/store/chatStore.ts
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { v4 as uuidv4 } from 'uuid'
import { chatService } from '@/services/chatService'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  visualizations?: any[]
  code?: any
}

interface ChatStore {
  messages: Message[]
  sessionId: string | null
  isStreaming: boolean
  error: string | null
  sendMessage: (content: string) => Promise<void>
  clearMessages: () => void
  setSessionId: (id: string) => void
}

export const useChatStore = create<ChatStore>()(
  persist(
    (set, get) => ({
      messages: [],
      sessionId: null,
      isStreaming: false,
      error: null,

      sendMessage: async (content: string) => {
        const { sessionId, messages } = get()
        
        // Add user message
        const userMessage: Message = {
          id: uuidv4(),
          role: 'user',
          content,
          timestamp: new Date(),
        }
        
        set({ messages: [...messages, userMessage], isStreaming: true, error: null })

        try {
          // Create assistant message placeholder
          const assistantMessageId = uuidv4()
          set({
            messages: [
              ...get().messages,
              {
                id: assistantMessageId,
                role: 'assistant',
                content: '',
                timestamp: new Date(),
              },
            ],
          })

          // Stream response
          let fullContent = ''
          const visualizations: any[] = []
          const code: any[] = []

          await chatService.streamMessage(
            content,
            sessionId,
            (chunk) => {
              if (chunk.type === 'content') {
                fullContent += chunk.content
                // Update the assistant message
                set({
                  messages: get().messages.map(msg =>
                    msg.id === assistantMessageId
                      ? { ...msg, content: fullContent }
                      : msg
                  ),
                })
              } else if (chunk.type === 'visualization') {
                visualizations.push(chunk.content)
                // Update visualizations
                set({
                  messages: get().messages.map(msg =>
                    msg.id === assistantMessageId
                      ? { ...msg, visualizations: [...visualizations] }
                      : msg
                  ),
                })
              } else if (chunk.type === 'code') {
                code.push(chunk.content)
                // Update code
                set({
                  messages: get().messages.map(msg =>
                    msg.id === assistantMessageId
                      ? { ...msg, code: code }
                      : msg
                  ),
                })
              }
            }
          )

          set({ isStreaming: false })
        } catch (error) {
          set({
            error: error instanceof Error ? error.message : 'An error occurred',
            isStreaming: false,
          })
        }
      },

      clearMessages: () => set({ messages: [], sessionId: null }),

      setSessionId: (id: string) => set({ sessionId: id }),
    }),
    {
      name: 'chat-storage',
      partialize: (state) => ({ sessionId: state.sessionId }),
    }
  )
)