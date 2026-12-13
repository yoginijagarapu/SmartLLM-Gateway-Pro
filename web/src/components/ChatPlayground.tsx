
import { useEffect, useRef, useState } from 'react'
import {
  Send,
  MessageSquare,
  Loader2,
  Trash2,
  Plus,
  Copy,
  Check,
  RefreshCw,
  Pencil,
  Download,
  X,
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './ChatPlayground.css'

type ChatMessage = {
  role: 'user' | 'assistant'
  content: string
  timestamp?: string
}

type Conversation = {
  id: string
  title: string
  messages: ChatMessage[]
  updatedAt: string
}

type ChatResponse = {
  message: string
  model: string
  provider: string
  request_id: string | null
  input_tokens: number
  output_tokens: number
  total_tokens: number
  estimated_cost: number
  cache_hit: boolean
}

function ChatPlayground() {
  const [provider, setProvider] = useState(() => {
    try {
      const saved = localStorage.getItem('smartllm_settings')
      return saved ? JSON.parse(saved).provider || 'groq' : 'groq'
    } catch {
      return 'groq'
    }
  })

  const [routingMode, setRoutingMode] = useState(() => {
    try {
      const saved = localStorage.getItem('smartllm_settings')
      return saved ? JSON.parse(saved).routingMode || 'manual' : 'manual'
    } catch {
      return 'manual'
    }
  })

  const [temperature, setTemperature] = useState(() => {
    try {
      const saved = localStorage.getItem('smartllm_settings')
      return saved && typeof JSON.parse(saved).temperature === 'number'
        ? JSON.parse(saved).temperature
        : 0.7
    } catch {
      return 0.7
    }
  })

  const [maxTokens, setMaxTokens] = useState(() => {
    try {
      const saved = localStorage.getItem('smartllm_settings')
      return saved && typeof JSON.parse(saved).maxTokens === 'number'
        ? JSON.parse(saved).maxTokens
        : 1000
    } catch {
      return 1000
    }
  })

  const [message, setMessage] = useState('')
  const chatMessagesRef = useRef<HTMLDivElement | null>(null)
  const abortControllerRef = useRef<AbortController | null>(null)
  const [conversationSearch, setConversationSearch] = useState('')
  const [editingMessageIndex, setEditingMessageIndex] = useState<number | null>(null)
  const [editedMessage, setEditedMessage] = useState('')
  const [renamingConversationId, setRenamingConversationId] = useState<string | null>(null)
  const [renamedConversationTitle, setRenamedConversationTitle] = useState('')
  const [messages, setMessages] = useState<ChatMessage[]>(() => {
    const savedConversations = localStorage.getItem('smartllm_conversations')

    if (savedConversations) {
      try {
        const parsed = JSON.parse(savedConversations) as Conversation[]

        if (Array.isArray(parsed) && parsed.length > 0) {
          return parsed[0].messages || []
        }
      } catch {
        console.error('Unable to restore conversation messages')
      }
    }

    const savedMessages = localStorage.getItem('smartllm_chat_history')

    if (!savedMessages) return []

    try {
      return JSON.parse(savedMessages) as ChatMessage[]
    } catch {
      return []
    }
  })

  const [conversations, setConversations] = useState<Conversation[]>(() => {
    const savedConversations = localStorage.getItem('smartllm_conversations')

    if (savedConversations) {
      try {
        const parsed = JSON.parse(savedConversations) as Conversation[]

        if (Array.isArray(parsed)) {
          return parsed
        }
      } catch {
        console.error('Unable to load saved conversations')
      }
    }

    if (messages.length === 0) return []

    const firstUserMessage = messages.find(
      (item) => item.role === 'user'
    )

    return [
      {
        id: crypto.randomUUID(),
        title: firstUserMessage?.content.slice(0, 40) || 'New Chat',
        messages,
        updatedAt: new Date().toISOString(),
      },
    ]
  })

  const [activeConversationId, setActiveConversationId] = useState<string | null>(
    () => conversations[0]?.id ?? null
  )

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [copiedMessageIndex, setCopiedMessageIndex] = useState<number | null>(null)
  const [lastResponse, setLastResponse] = useState<ChatResponse | null>(null)

  useEffect(() => {
    localStorage.setItem(
      'smartllm_conversations',
      JSON.stringify(conversations)
    )
  }, [conversations])

  useEffect(() => {
    if (!activeConversationId) return

    setConversations((previous) =>
      previous.map((conversation) =>
        conversation.id === activeConversationId
          ? {
              ...conversation,
              messages,
              title:
                messages.find((item) => item.role === 'user')
                  ?.content.slice(0, 40) || 'New Chat',
              updatedAt: new Date().toISOString(),
            }
          : conversation
      )
    )
  }, [messages, activeConversationId])

   useEffect(() => {
    localStorage.setItem(
      'smartllm_chat_history',
      JSON.stringify(messages)
    )
  }, [messages])

   useEffect(() => {
    const chatContainer = chatMessagesRef.current

    if (chatContainer) {
      chatContainer.scrollTo({
        top: chatContainer.scrollHeight,
        behavior: 'smooth',
      })
    }
  }, [messages])

  async function sendMessage() {
    const userMessage = message.trim()

    if (!userMessage || loading) return

    const updatedMessages: ChatMessage[] = [
      ...messages,
      {
        role: 'user',
        content: userMessage,
        timestamp: new Date().toISOString(),
      },
    ]

    if (!activeConversationId) {
      const newId = crypto.randomUUID()

      setActiveConversationId(newId)

      setConversations((previous) => [
        ...previous,
        {
          id: newId,
          title: userMessage.slice(0, 40),
          messages: updatedMessages,
          updatedAt: new Date().toISOString(),
        },
      ])
    }

    setMessages(updatedMessages)
    setMessage('')
    setError('')
    setLastResponse(null)
    setLoading(true)

    const controller = new AbortController()
    abortControllerRef.current = controller

    try {
      const response = await fetch('/api/v1/chat/completions', {
        signal: controller.signal,
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'default',
          provider,
          routing_mode: routingMode,
          messages: updatedMessages,
          temperature,
          max_tokens: maxTokens,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to get an AI response.'
        )
      }

      const result = data as ChatResponse

      setMessages([
        ...updatedMessages,
        {
          role: 'assistant',
          content: result.message,
          timestamp: new Date().toISOString(),
        },
      ])

      setLastResponse(result)
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') {
        setError('Generation stopped.')
        return
      }
      setError(
        err instanceof Error ? err.message : 'Something went wrong.'
      )
    } finally {
      if (abortControllerRef.current === controller) {
        abortControllerRef.current = null
      }

      setLoading(false)
    }
    }

    function stopGeneration() {
      abortControllerRef.current?.abort()
    }

  function clearChat() {
    setMessages([])
    setMessage('')
    setError('')
    setLastResponse(null)
    setEditingMessageIndex(null)
    setEditedMessage('')
  }

  async function copyMessage(content: string, index: number) {
    try {
      await navigator.clipboard.writeText(content)
      setCopiedMessageIndex(index)

      window.setTimeout(() => {
        setCopiedMessageIndex(null)
      }, 2000)
    } catch {
      setError('Unable to copy message. Please try again.')
    }
  }

  async function regenerateResponse(index: number) {
    if (loading) return

    let userMessageIndex = index - 1

    while (
      userMessageIndex >= 0 &&
      messages[userMessageIndex].role !== 'user'
    ) {
      userMessageIndex--
    }

    if (userMessageIndex < 0) {
      setError('Unable to find the question for this response.')
      return
    }

    const promptMessages = messages.slice(0, index)

    setError('')
    setLastResponse(null)
    setLoading(true)

    try {
      const response = await fetch('/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'default',
          provider,
          routing_mode: routingMode,
          messages: promptMessages,
          bypass_cache: true,
          temperature,
          max_tokens: maxTokens,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to regenerate the AI response.'
        )
      }

      const result = data as ChatResponse

      setMessages([
        ...promptMessages,
        {
          role: 'assistant',
          content: result.message,
          timestamp: new Date().toISOString(),
        },
      ])

      setLastResponse(result)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong.'
      )
    } finally {
      setLoading(false)
    }
  }

  function startEditingMessage(index: number, content: string) {
    setEditingMessageIndex(index)
    setEditedMessage(content)
    setError('')
  }

  async function saveEditedMessage(index: number) {
    if (loading) return

    const updatedContent = editedMessage.trim()

    if (!updatedContent) {
      setError('Message cannot be empty.')
      return
    }

    const promptMessages: ChatMessage[] = [
      ...messages.slice(0, index),
      {
        role: 'user',
        content: updatedContent,
        timestamp: new Date().toISOString(),
      },
    ]

    setMessages(promptMessages)
    setEditingMessageIndex(null)
    setEditedMessage('')
    setLoading(true)
    setError('')
    setLastResponse(null)

    try {
      const response = await fetch('/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: 'default',
          provider,
          routing_mode: routingMode,
          messages: promptMessages,
          bypass_cache: true,
          temperature,
          max_tokens: maxTokens,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to regenerate the response after editing.'
        )
      }

      const result = data as ChatResponse

      setMessages([
        ...promptMessages,
        {
          role: 'assistant',
          content: result.message,
          timestamp: new Date().toISOString(),
        },
      ])

      setLastResponse(result)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong.'
      )
    } finally {
      setLoading(false)
    }
  }

  function startNewChat() {
    const newId = crypto.randomUUID()

    const newConversation: Conversation = {
      id: newId,
      title: 'New Chat',
      messages: [],
      updatedAt: new Date().toISOString(),
    }

    setConversations((previous) => [
      newConversation,
      ...previous,
    ])

    setActiveConversationId(newId)
    setMessages([])
    setMessage('')
    setError('')
    setLastResponse(null)
    setEditingMessageIndex(null)
    setEditedMessage('')
  }

  function switchConversation(id: string) {
    const selectedConversation = conversations.find(
      (conversation) => conversation.id === id
    )

    if (!selectedConversation) return

    setActiveConversationId(id)
    setMessages(selectedConversation.messages)
    setMessage('')
    setError('')
    setLastResponse(null)
    setEditingMessageIndex(null)
    setEditedMessage('')
  }
    function startRenamingConversation(conversation: Conversation) {
    setRenamingConversationId(conversation.id)
    setRenamedConversationTitle(conversation.title)
  }

  function saveConversationTitle(id: string) {
    const newTitle = renamedConversationTitle.trim()

    if (!newTitle) return

    setConversations((previous) =>
      previous.map((conversation) =>
        conversation.id === id
          ? {
              ...conversation,
              title: newTitle,
              updatedAt: new Date().toISOString(),
            }
          : conversation
      )
    )

    setRenamingConversationId(null)
    setRenamedConversationTitle('')
  }

  function cancelRenamingConversation() {
    setRenamingConversationId(null)
    setRenamedConversationTitle('')
  }

  function exportConversation() {
    const activeConversation = conversations.find(
      (conversation) => conversation.id === activeConversationId
    )

    if (!activeConversation || messages.length === 0) return

    const exportContent = [
      `Conversation: ${activeConversation.title}`,
      `Exported: ${new Date().toLocaleString()}`,
      '='.repeat(50),
      '',
      ...messages.flatMap((chatMessage) => [
        `${chatMessage.role.toUpperCase()}${
          chatMessage.timestamp
            ? ` (${new Date(chatMessage.timestamp).toLocaleString()})`
            : ''
        }`,
        chatMessage.content,
        '',
      ]),
    ].join('\n')

    const blob = new Blob([exportContent], {
      type: 'text/plain;charset=utf-8',
    })

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    const safeTitle =
      activeConversation.title.replace(/[^a-z0-9-_]+/gi, '_') ||
      'conversation'

    link.href = url
    link.download = `${safeTitle}.txt`

    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    URL.revokeObjectURL(url)
  }

  function deleteConversation(id: string) {
    const conversationToDelete = conversations.find(
      (conversation) => conversation.id === id
    )
    if (!conversationToDelete) return

    const confirmed = window.confirm(
      `Are you sure you want to delete "${conversationToDelete.title}"?`
    )
     if (!confirmed) return

    const remainingConversations = conversations.filter(
      (conversation) => conversation.id !== id
    )

    setConversations(remainingConversations)

    if (activeConversationId === id) {
      if (remainingConversations.length > 0) {
        switchConversation(remainingConversations[0].id)
      } else {
        setActiveConversationId(null)
        setMessages([])
        setMessage('')
        setError('')
        setLastResponse(null)
        setEditingMessageIndex(null)
        setEditedMessage('')
      }
    }
  }

  // Search conversation titles and message contents.
  const filteredConversations = conversations.filter((conversation) => {
    const searchTerm = conversationSearch.trim().toLowerCase()

    if (!searchTerm) return true

    const titleMatches = conversation.title.toLowerCase().includes(searchTerm)

    const messageMatches = conversation.messages.some((item) =>
      item.content.toLowerCase().includes(searchTerm)
    )

    return titleMatches || messageMatches
  })

  return (
    <section className="chat-playground">
      <div className="chat-header">
        <div>
          <h2>
            <MessageSquare size={22} /> LLM Chat Playground
          </h2>
          <p>Test your AI gateway with different providers.</p>
        </div>

        <div className="chat-header-actions">
                   <button
            className="chat-export-button"
            onClick={exportConversation}
            disabled={!activeConversationId || messages.length === 0}
            title="Download this conversation as a text file"
          >
            <Download size={16} /> Export Chat
          </button>

          <button
            className="chat-clear-button"
            onClick={clearChat}
          >
            <Trash2 size={16} /> Clear Chat
          </button>
        </div>
      </div>

      <div className="chat-settings">
        <label>
          Provider
          <select
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
            disabled={loading || routingMode === 'auto'}
          >
            <option value="groq">Groq</option>
            <option value="openai">OpenAI</option>
          </select>
        </label>

        <label>
          Routing Mode
          <select
            value={routingMode}
            onChange={(e) => setRoutingMode(e.target.value)}
            disabled={loading}
          >
            <option value="manual">Manual</option>
            <option value="auto">Automatic</option>
          </select>
        </label>

        <label>
          Temperature: {temperature.toFixed(1)}
          <input
            type="range"
            min="0"
            max="2"
            step="0.1"
            value={temperature}
            onChange={(e) => setTemperature(Number(e.target.value))}
            disabled={loading}
          />
        </label>

        <label>
          Maximum Output Tokens: {maxTokens}
          <input
            type="range"
            min="100"
            max="4000"
            step="100"
            value={maxTokens}
            onChange={(e) => setMaxTokens(Number(e.target.value))}
            disabled={loading}
          />
        </label>
      </div>

      <div className="conversation-sidebar">
        <h3>Conversations</h3>

        <input
          type="text"
          className="conversation-search-input"
          placeholder="Search conversations..."
          value={conversationSearch}
          onChange={(e) => setConversationSearch(e.target.value)}
        />

        {conversations.length === 0 ? (
          <p className="no-conversations">No conversations yet</p>
        ) : filteredConversations.length === 0 ? (
          <p className="no-conversations">
            No matching conversations found
          </p>
        ) : (
          filteredConversations.map((conversation) => (
            <div
              key={conversation.id}
              className={`conversation-item ${
                activeConversationId === conversation.id ? 'active' : ''
              }`}
            >
                            {renamingConversationId === conversation.id ? (
                <div className="conversation-rename-form">
                  <input
                    type="text"
                    value={renamedConversationTitle}
                    onChange={(e) =>
                      setRenamedConversationTitle(e.target.value)
                    }
                    className="conversation-rename-input"
                    autoFocus
                  />

                  <button
                    type="button"
                    onClick={() => saveConversationTitle(conversation.id)}
                    disabled={!renamedConversationTitle.trim()}
                  >
                    Save
                  </button>

                  <button
                    type="button"
                    onClick={cancelRenamingConversation}
                  >
                    Cancel
                  </button>
                </div>
              ) : (
                <>
                  <button
                    className="conversation-select"
                    onClick={() => switchConversation(conversation.id)}
                  >
                    <MessageSquare size={16} />
                    <span>{conversation.title}</span>
                  </button>

                  <button
                    type="button"
                    className="conversation-rename"
                    onClick={() => startRenamingConversation(conversation)}
                    title="Rename conversation"
                  >
                    <Pencil size={14} />
                  </button>
                </>
              )}

              <button
                className="conversation-delete"
                onClick={() => deleteConversation(conversation.id)}
                title="Delete conversation"
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))
        )}
      </div>

      <div className="chat-messages" ref={chatMessagesRef}>
        {messages.length === 0 && (
          <div className="chat-empty">
            <MessageSquare size={38} />
            <h3>Start a conversation</h3>
            <p>Send a message to test your LLM Gateway.</p>
          </div>
        )}

        {messages.map((item, index) => (
          <div
            key={index}
            className={`chat-message ${item.role}`}
          >
            <div className="chat-message-header">
              <span>
                {item.role === 'user' ? 'You' : 'AI Assistant'}
              </span>

              <time>
                {item.timestamp
                  ? new Date(item.timestamp).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })
                  : 'Earlier'}
              </time>
            </div>

            {item.role === 'assistant' ? (
              <>
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {item.content}
                </ReactMarkdown>

                <div className="chat-message-actions">
                  <button
                    type="button"
                    className="chat-copy-button"
                    onClick={() => void copyMessage(item.content, index)}
                  >
                    {copiedMessageIndex === index ? (
                      <Check size={14} />
                    ) : (
                      <Copy size={14} />
                    )}
                    {copiedMessageIndex === index ? 'Copied!' : 'Copy'}
                  </button>

                  <button
                    type="button"
                    className="chat-copy-button"
                    onClick={() => void regenerateResponse(index)}
                    disabled={loading}
                    title="Generate a new response"
                  >
                    <RefreshCw size={14} />
                    Regenerate
                  </button>
                </div>
              </>
            ) : (
              <>
                {editingMessageIndex === index ? (
                  <div className="chat-edit-container">
                    <textarea
                      value={editedMessage}
                      onChange={(e) => setEditedMessage(e.target.value)}
                      rows={3}
                      disabled={loading}
                    />

                    <div className="chat-message-actions">
                      <button
                        type="button"
                        className="chat-copy-button"
                        onClick={() => void saveEditedMessage(index)}
                        disabled={loading || !editedMessage.trim()}
                      >
                        <RefreshCw size={14} />
                        Save &amp; Regenerate
                      </button>

                      <button
                        type="button"
                        className="chat-copy-button"
                        onClick={() => {
                          setEditingMessageIndex(null)
                          setEditedMessage('')
                          setError('')
                        }}
                        disabled={loading}
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <p>{item.content}</p>

                    <div className="chat-message-actions">
                      <button
                        type="button"
                        className="chat-copy-button"
                        onClick={() => startEditingMessage(index, item.content)}
                        disabled={loading}
                        title="Edit your message"
                      >
                        <Pencil size={14} />
                        Edit
                      </button>
                    </div>
                  </>
                )}
              </>
            )}
          </div>
        ))}

        {loading && (
          <div className="chat-loading">
            <Loader2 size={18} className="spinning" />
            Waiting for AI response...
          </div>
        )}
      </div>

      {error && (
        <div className="chat-error">
          {error}
        </div>
      )}

      {lastResponse && (
        <div className="chat-metadata">
          <h3>Request Details</h3>

          <div className="chat-metadata-grid">
            <p>Provider: <strong>{lastResponse.provider}</strong></p>
            <p>Model: <strong>{lastResponse.model}</strong></p>
            <p>Input Tokens: <strong>{lastResponse.input_tokens}</strong></p>
            <p>Output Tokens: <strong>{lastResponse.output_tokens}</strong></p>
            <p>Total Tokens: <strong>{lastResponse.total_tokens}</strong></p>
            <p>
              Estimated Cost:{' '}
              <strong>${lastResponse.estimated_cost.toFixed(7)}</strong>
            </p>
            <p>Cache Hit: <strong>{lastResponse.cache_hit ? 'Yes' : 'No'}</strong></p>
          </div>
        </div>
      )}

      <form
        className="chat-input-area"
        onSubmit={(e) => {
          e.preventDefault()
          void sendMessage()
        }}
      >
      <textarea
        value={message}
        onChange={(e) => setMessage(e.target.value.slice(0, 4000))}
        maxLength={4000}
         onKeyDown={(e) => {
          if (e.ctrlKey && e.key === 'Enter') {
            e.preventDefault()
            void sendMessage()
          }
        }}
        placeholder="Type your message here..."
        rows={3}
        disabled={loading}
      />

      <span className="chat-character-count">
        {4000 - message.length} characters remaining
      </span>
        {message.trim() && (
          <button
            type="button"
            className="chat-clear-input-button"
            onClick={() => setMessage('')}
            disabled={loading}
            title="Clear message input"
          >
            <X size={16} />
            Clear
          </button>
        )}

        {loading && abortControllerRef.current && (
          <button
            type="button"
            className="stop-generating-button"
            onClick={stopGeneration}
          >
            Stop Generating
          </button>
        )}

        <button
          type="submit"
          disabled={loading || !message.trim()}
        >
          {loading ? <Loader2 size={18} /> : <Send size={18} />}
          {loading ? 'Sending...' : 'Send'}
        </button>
      </form>
    </section>
  )
}

export default ChatPlayground
