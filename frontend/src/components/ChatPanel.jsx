import { useState, useRef, useEffect } from 'react';
import { sendChat } from '../api/client';
import MessageBubble from './MessageBubble';

const MODES = [
  { key: 'general', label: '💬 General' },
  { key: 'explain', label: '📖 Explain' },
  { key: 'debug', label: '🐛 Debug' },
  { key: 'document', label: '📝 Document' },
  { key: 'test', label: '🧪 Tests' },
];

const SUGGESTIONS = [
  "Where is authentication handled?",
  "What does the main entry point do?",
  "Are there any potential security issues?",
  "Explain the database models",
];

export default function ChatPanel({ repo, messages, onAddMessage }) {
  const [input, setInput] = useState('');
  const [mode, setMode] = useState('general');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Focus input when repo changes
  useEffect(() => {
    inputRef.current?.focus();
  }, [repo]);

  const handleSend = async (text) => {
    const question = text || input.trim();
    if (!question || loading) return;

    // Add user message
    onAddMessage({ role: 'user', content: question });
    setInput('');
    setLoading(true);

    try {
      const res = await sendChat(question, repo.id, mode);
      onAddMessage({
        role: 'assistant',
        content: res.data.answer,
        sources: res.data.sources,
        model: res.data.model,
      });
    } catch (err) {
      const errorMsg = err.response?.data?.detail || 'Something went wrong. Please try again.';
      onAddMessage({
        role: 'assistant',
        content: `⚠️ Error: ${errorMsg}`,
        sources: [],
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const isReady = repo.status === 'ready';

  return (
    <>
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-info">
          <h2>
            {repo.name}
            {repo.status !== 'ready' && (
              <span style={{ color: 'var(--warning)', fontSize: '0.75rem', marginLeft: 8 }}>
                ({repo.status}...)
              </span>
            )}
          </h2>
          <p>
            {repo.file_count} files • {repo.chunk_count} chunks indexed
          </p>
        </div>

        <div className="chat-mode-selector">
          {MODES.map((m) => (
            <button
              key={m.key}
              className={`mode-btn ${mode === m.key ? 'active' : ''}`}
              onClick={() => setMode(m.key)}
              id={`mode-${m.key}`}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && isReady && (
          <div className="empty-state">
            <div className="empty-state-icon">💬</div>
            <h2>Ask anything about this repo</h2>
            <p>I've analyzed the codebase and I'm ready to help. Try one of these:</p>
            <div className="empty-state-suggestions">
              {SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  className="suggestion-btn"
                  onClick={() => handleSend(s)}
                  id={`suggestion-${i}`}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.length === 0 && !isReady && (
          <div className="empty-state">
            <div className="empty-state-icon">⏳</div>
            <h2>Ingesting Repository...</h2>
            <p>
              Currently {repo.status}. Please wait until the repository is fully indexed before asking questions.
            </p>
          </div>
        )}

        {messages.map((msg, i) => (
          <MessageBubble key={i} message={msg} />
        ))}

        {loading && (
          <div className="message assistant">
            <div className="message-avatar">🚀</div>
            <div className="message-body">
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-area">
        <div className="chat-input-wrapper">
          <textarea
            ref={inputRef}
            className="chat-input"
            placeholder={
              isReady
                ? "Ask about the codebase... (Shift+Enter for new line)"
                : "Waiting for repository to finish indexing..."
            }
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={!isReady || loading}
            rows={1}
            id="chat-input"
          />
          <button
            className="send-btn"
            onClick={() => handleSend()}
            disabled={!input.trim() || !isReady || loading}
            id="send-btn"
          >
            ➤
          </button>
        </div>
      </div>
    </>
  );
}
