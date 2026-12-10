
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import {
  Bot,
  Calculator,
  FileText,
  Clock,
  Send,
  Loader2,
  Sparkles,
  User,
  CheckCircle,
  AlertCircle,
} from 'lucide-react'

interface AgentResponse {
  success: boolean
  response: string
}

interface Message {
  id: number
  role: 'user' | 'agent'
  content: string
  timestamp: string
  success?: boolean
}

function AgentPage() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function sendMessage(text?: string) {
    const userMessage = (text ?? message).trim()

    if (!userMessage || loading) return

    setMessages((previous) => [
      ...previous,
      {
        id: Date.now(),
        role: 'user',
        content: userMessage,
        timestamp: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
        }),
      },
    ])

    setMessage('')
    setError('')
    setLoading(true)

    try {
      const response = await fetch('/api/v1/agent/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'The AI agent could not process your request.'
        )
      }

      const result = data as AgentResponse

      setMessages((previous) => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'agent',
          content: result.response,
          timestamp: new Date().toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          }),
          success: result.success,
        },
      ])
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  function clearConversation() {
    setMessages([])
    setError('')
    setMessage('')
  }

  const examples = [
    {
      icon: Calculator,
      title: 'Calculate',
      description: 'Calculate 250 * 48',
      prompt: 'Calculate 250 * 48',
    },
    {
      icon: FileText,
      title: 'Analyze Text',
      description: 'Analyze this text: SmartLLM Gateway Pro is an AI project.',
      prompt:
        'Analyze this text: SmartLLM Gateway Pro is an AI project.',
    },
    {
      icon: Clock,
      title: 'Date & Time',
      description: 'What is the current date and time in India?',
      prompt: 'What is the current date and time in India?',
    },
  ]

  return (
    <section className="agent-page">
      <div className="agent-heading">
        <div>
          <h1>AI Agent</h1>
          <p>
            Interact with an intelligent agent that can understand
            requests and execute tools.
          </p>
        </div>

        <button
          className="agent-clear-button"
          onClick={clearConversation}
          disabled={loading || messages.length === 0}
        >
          Clear Conversation
        </button>
      </div>

      <div className="agent-status">
        <span className="agent-status-dot" />
        AI Agent Ready
        <span className="agent-provider-label">
          Powered by Groq
        </span>
      </div>

      <div className="agent-tools-panel">
        <div className="agent-panel-heading">
          <h2>Available Tools</h2>
          <span>3 tools enabled</span>
        </div>

        <div className="agent-tools-grid">
          {examples.map((tool) => {
            const Icon = tool.icon

            return (
              <article className="agent-tool-card" key={tool.title}>
                <Icon size={22} />
                <h3>{tool.title}</h3>
                <p>{tool.description}</p>
              </article>
            )
          })}
        </div>
      </div>

      <div className="agent-chat-panel">
        <div className="agent-chat-heading">
          <div>
            <Bot size={21} />
            <h2>Agent Conversation</h2>
          </div>
          <span>{messages.length} messages</span>
        </div>

        {messages.length === 0 && (
          <div className="agent-empty-state">
            <div className="agent-empty-icon">
              <Sparkles size={30} />
            </div>

            <h3>How can I help you?</h3>
            <p>
              Ask me to calculate, analyze text, or get the
              current date and time.
            </p>

            <div className="agent-example-list">
              {examples.map((example) => (
                <button
                  key={example.title}
                  onClick={() => sendMessage(example.prompt)}
                  disabled={loading}
                >
                  {example.description}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.length > 0 && (
          <div className="agent-messages">
            {messages.map((item) => (
              <article
                className={`agent-message ${item.role}`}
                key={item.id}
              >
                <div className="agent-message-icon">
                  {item.role === 'user' ? (
                    <User size={18} />
                  ) : (
                    <Bot size={18} />
                  )}
                </div>

                <div className="agent-message-content">
                  <div className="agent-message-meta">
                    <strong>
                      {item.role === 'user' ? 'You' : 'AI Agent'}
                    </strong>
                    <span className="agent-message-time">
                      {item.timestamp}
                    </span>
                  </div>

                  {item.role === 'agent' ? (
                    <div className="agent-markdown-content">
                      <ReactMarkdown>
                        {item.content}
                      </ReactMarkdown>
                    </div>
                  ) : (
                    <p>{item.content}</p>
                  )}

                  {item.role === 'agent' && item.success && (
                    <span className="agent-success-label">
                      <CheckCircle size={14} />
                      Completed
                    </span>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}

        {loading && (
          <div className="agent-loading">
            <Loader2 size={19} className="agent-spinner" />
            The agent is processing your request...
          </div>
        )}

        {error && (
          <div className="agent-error">
            <AlertCircle size={17} />
            {error}
          </div>
        )}

        <form
          className="agent-input-area"
          onSubmit={(event) => {
            event.preventDefault()
            sendMessage()
          }}
        >
          <textarea
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Ask your AI agent something..."
            maxLength={5000}
            rows={3}
            disabled={loading}
          />

          <div className="agent-input-footer">
            <span>{message.length}/5000 characters</span>

            <button
              type="submit"
              disabled={loading || !message.trim()}
            >
              <Send size={17} />
              Send
            </button>
          </div>
        </form>
      </div>
    </section>
  )
}

export default AgentPage
