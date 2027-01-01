import { useState, type FormEvent } from 'react'
import { BookOpen, Bot, LoaderCircle, Send, Sparkles, User } from 'lucide-react'
import { sendCopilotMessage } from '../services/copilotService'
import type { CopilotChatResponse } from '../types/copilot'
import './Copilot.css'

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  response?: CopilotChatResponse
}

const suggestions = [
  'How should missing sensor values be handled?',
  'Explain machine failure risk prediction.',
  'What maintenance information is available?',
]

export default function Copilot() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const question = query.trim()

    if (!question || loading) return

    setMessages((previous) => [...previous, { role: 'user', content: question }])
    setQuery('')
    setError('')
    setLoading(true)

    try {
      const response = await sendCopilotMessage({ query: question })
      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: response.answer,
          response,
        },
      ])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to contact Industrial Copilot.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="copilot-page">
      <header className="copilot-header">
        <div>
          <div className="copilot-eyebrow"><Sparkles size={15} /> MECHSENSE INTELLIGENCE</div>
          <h1>Industrial Copilot</h1>
          <p>Ask questions about machine health, maintenance and your knowledge base.</p>
        </div>
        <div className="copilot-status"><span /> AI Assistant</div>
      </header>

      <section className="copilot-workspace">
        <div className="copilot-conversation">
          {messages.length === 0 ? (
            <div className="copilot-welcome">
              <div className="copilot-welcome-icon"><Bot size={34} /></div>
              <h2>Your Industrial AI Assistant</h2>
              <p>
                Get answers grounded in your uploaded maintenance documents.
                Ask a question to get started.
              </p>
              <div className="copilot-suggestions">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => setQuery(suggestion)}
                  >
                    <Sparkles size={15} />
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="copilot-messages">
              {messages.map((message, index) => (
                <article className={`copilot-message ${message.role}`} key={index}>
                  <div className="copilot-avatar">
                    {message.role === 'assistant' ? <Bot size={19} /> : <User size={19} />}
                  </div>
                  <div className="copilot-message-body">
                    <span className="copilot-message-author">
                      {message.role === 'assistant' ? 'Industrial Copilot' : 'You'}
                    </span>
                    <p className="copilot-answer">
  {message.content.replace(/\s*\[Source:[^\]]*\]/gi, '').split(/(\*\*[^*]+\*\*)/g).map((part, partIndex) =>
    part.startsWith('**') && part.endsWith('**')
      ? <strong key={partIndex}>{part.slice(2, -2)}</strong>
      : part
  )}
</p>

                    {message.response && (
                      <>
                        <div className={`copilot-grounding ${message.response.grounded ? 'verified' : 'unverified'}`}>
                          <span />
                          {message.response.grounded
                            ? 'Grounded in knowledge base'
                            : 'Not verified against knowledge base'}
                        </div>

                        {message.response.sources.length > 0 && (
                          <div className="copilot-sources">
                            <strong><BookOpen size={15} /> Sources</strong>
                            {message.response.sources.map((source, sourceIndex) => (
                              <div className="copilot-source" key={`${source.document_id}-${source.chunk_index}-${sourceIndex}`}>
                                <span>{source.title}</span>
                                <small>Chunk {source.chunk_index}</small>
                              </div>
                            ))}
                          </div>
                        )}
                      </>
                    )}
                  </div>
                </article>
              ))}

              {loading && (
                <div className="copilot-thinking">
                  <LoaderCircle size={18} className="copilot-spinner" />
                  Searching knowledge and preparing an answer...
                </div>
              )}
            </div>
          )}

          {error && <div className="copilot-error">{error}</div>}
        </div>

        <form className="copilot-composer" onSubmit={handleSubmit}>
          <textarea
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Ask about machine maintenance, sensor readings or failure risks..."
            rows={2}
            disabled={loading}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault()
                event.currentTarget.form?.requestSubmit()
              }
            }}
          />
          <button type="submit" disabled={loading || !query.trim()} aria-label="Send message">
            {loading ? <LoaderCircle size={19} className="copilot-spinner" /> : <Send size={19} />}
            <span>Send</span>
          </button>
          <small>Enter to send · Shift + Enter for a new line</small>
        </form>
      </section>

      <footer className="copilot-disclaimer">
        AI-generated responses are decision-support information. Verify recommendations with a qualified engineer.
      </footer>
    </main>
  )
}