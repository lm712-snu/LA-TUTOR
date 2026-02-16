// frontend/components/chat-input.tsx
import React, { useState, useRef, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Send, Paperclip, Mic, Square } from 'lucide-react'
import { cn } from '@/lib/utils'

interface ChatInputProps {
  onSend: (message: string) => void
  disabled?: boolean
}

const ChatInput: React.FC<ChatInputProps> = ({ onSend, disabled }) => {
  const [input, setInput] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`
    }
  }, [input])

  const handleSubmit = () => {
    if (input.trim() && !disabled) {
      onSend(input)
      setInput('')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleFileUpload = () => {
    // Implement file upload (images, PDFs, etc.)
  }

  const handleVoiceInput = () => {
    if (!isRecording) {
      // Start voice recording
      if ('webkitSpeechRecognition' in window) {
        const recognition = new (window as any).webkitSpeechRecognition()
        recognition.continuous = false
        recognition.interimResults = false
        
        recognition.onstart = () => {
          setIsRecording(true)
        }
        
        recognition.onresult = (event: any) => {
          const transcript = event.results[0][0].transcript
          setInput(prev => prev + ' ' + transcript)
          setIsRecording(false)
        }
        
        recognition.onerror = () => {
          setIsRecording(false)
        }
        
        recognition.start()
      }
    } else {
      setIsRecording(false)
    }
  }

  return (
    <motion.div
      className="relative"
      initial={{ y: 20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      <div className="flex items-end gap-2 bg-background border border-border rounded-lg p-2 shadow-lg">
        <Button
          variant="ghost"
          size="icon"
          onClick={handleFileUpload}
          className="shrink-0"
          disabled={disabled}
        >
          <Paperclip className="h-5 w-5" />
        </Button>

        <Textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about linear algebra in n-dimensions..."
          className="min-h-[40px] max-h-[200px] resize-none border-0 focus-visible:ring-0 p-2"
          disabled={disabled}
          rows={1}
        />

        <Button
          variant="ghost"
          size="icon"
          onClick={handleVoiceInput}
          className={cn(
            'shrink-0 transition-colors',
            isRecording && 'text-red-500 animate-pulse'
          )}
          disabled={disabled}
        >
          {isRecording ? <Square className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
        </Button>

        <Button
          onClick={handleSubmit}
          disabled={!input.trim() || disabled}
          className="shrink-0"
          size="icon"
        >
          <Send className="h-5 w-5" />
        </Button>
      </div>

      {/* Suggestions */}
      <div className="flex gap-2 mt-2 overflow-x-auto pb-2">
        {suggestions.map((suggestion, index) => (
          <Button
            key={index}
            variant="outline"
            size="sm"
            onClick={() => onSend(suggestion)}
            disabled={disabled}
            className="whitespace-nowrap"
          >
            {suggestion}
          </Button>
        ))}
      </div>
    </motion.div>
  )
}

const suggestions = [
  'Explain vectors in ℝⁿ',
  'What is the dot product?',
  'Show eigenvalues in 4D',
  'Matrix transformations',
  'Basis vectors in ℝ³',
]

export default ChatInput