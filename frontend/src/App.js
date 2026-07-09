import React, { useState, useRef, useEffect } from 'react';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [showSidebar, setShowSidebar] = useState(true);
  const [currentSteps, setCurrentSteps] = useState([]);
  const chatEndRef = useRef(null);

  useEffect(() => {
    fetchConversations();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentSteps]);

  const fetchConversations = async () => {
    try {
      const res = await fetch(`${API_URL}/conversations`);
      const data = await res.json();
      setConversations(data.conversations);
    } catch (err) {
      console.error('Failed to fetch conversations:', err);
    }
  };

  const loadConversation = async (id) => {
    try {
      const res = await fetch(`${API_URL}/conversations/${id}`);
      const data = await res.json();
      const formatted = data.messages.map(msg => ({
        role: msg.role,
        content: msg.content,
      }));
      setMessages(formatted);
      setConversationId(id);
      setCurrentSteps([]);
    } catch (err) {
      console.error('Failed to load conversation:', err);
    }
  };

  const newChat = () => {
    setMessages([]);
    setConversationId(null);
    setCurrentSteps([]);
  };

  const deleteConversation = async (id, e) => {
    e.stopPropagation();
    try {
      await fetch(`${API_URL}/conversations/${id}`, { method: 'DELETE' });
      fetchConversations();
      if (conversationId === id) newChat();
    } catch (err) {
      console.error('Failed to delete:', err);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMsg = { role: 'user', content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    setCurrentSteps([]);

    try {
      const response = await fetch(`${API_URL}/agent/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMsg.content,
          conversation_id: conversationId,
        }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let fullAnswer = '';

      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.trim() || !line.startsWith('data: ')) continue;
          const data = line.slice(6);

          try {
            const parsed = JSON.parse(data);
            
            if (parsed.type === 'status') {
              // Show status
            } else if (parsed.type === 'tool_use') {
              setCurrentSteps(prev => [...prev, {
                tool: parsed.tool,
                input: parsed.input,
                status: 'running',
              }]);
            } else if (parsed.type === 'answer') {
              fullAnswer = parsed.content;
              setMessages(prev => {
                const updated = [...prev];
                updated[updated.length - 1] = {
                  ...updated[updated.length - 1],
                  content: fullAnswer,
                };
                return updated;
              });
              // Mark tool steps as done
              setCurrentSteps(prev => prev.map(s => ({ ...s, status: 'done' })));
            } else if (parsed.type === 'done') {
              if (parsed.conversation_id) {
                setConversationId(parsed.conversation_id);
                fetchConversations();
              }
            } else if (parsed.type === 'error') {
              setMessages(prev => {
                const updated = [...prev];
                updated[updated.length - 1] = {
                  ...updated[updated.length - 1],
                  content: `❌ Error: ${parsed.content}`,
                };
                return updated;
              });
            }
          } catch (e) {
            // partial data, skip
          }
        }
      }
    } catch (err) {
      setMessages(prev => {
        const updated = [...prev];
        updated[updated.length - 1] = {
          ...updated[updated.length - 1],
          content: '❌ Connection error. Please check if the backend is running.',
        };
        return updated;
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const renderContent = (content) => {
    // Simple markdown-like rendering
    const lines = content.split('\n');
    return lines.map((line, i) => {
      // Bold
      line = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      // Code inline
      line = line.replace(/`([^`]+)`/g, '<code>$1</code>');
      
      if (line.startsWith('### ')) {
        return <h3 key={i}>{line.slice(4)}</h3>;
      }
      if (line.startsWith('## ')) {
        return <h2 key={i}>{line.slice(3)}</h2>;
      }
      if (line.startsWith('- ')) {
        return <li key={i}>{line.slice(2)}</li>;
      }
      if (/^\d+\.\s/.test(line)) {
        return <div key={i} dangerouslySetInnerHTML={{ __html: line }} />;
      }
      if (line.trim() === '') return <br key={i} />;
      return <p key={i} dangerouslySetInnerHTML={{ __html: line }} />;
    });
  };

  const toolIcons = {
    calculator: '🧮',
    search_web: '🔍',
    weather: '🌤️',
    run_python: '🐍',
  };

  const toolLabels = {
    calculator: 'Calculator',
    search_web: 'Web Search',
    weather: 'Weather',
    run_python: 'Code',
  };

  return (
    <div className="app">
      {/* Sidebar */}
      <div className={`sidebar ${showSidebar ? 'open' : 'closed'}`}>
        <div className="sidebar-header">
          <h2>💬 Chats</h2>
          <button className="new-chat-btn" onClick={newChat}>+</button>
        </div>
        <div className="conv-list">
          {conversations.length === 0 ? (
            <p className="empty">No conversations yet</p>
          ) : (
            conversations.map(conv => (
              <div
                key={conv.id}
                className={`conv-item ${conv.id === conversationId ? 'active' : ''}`}
                onClick={() => loadConversation(conv.id)}
              >
                <span className="conv-preview">{conv.preview}</span>
                <button className="conv-delete" onClick={(e) => deleteConversation(conv.id, e)}>🗑️</button>
              </div>
            ))
          )}
        </div>
        <div className="sidebar-footer">
          <button className="toggle-btn" onClick={() => setShowSidebar(!showSidebar)}>
            {showSidebar ? '◀' : '▶'}
          </button>
        </div>
      </div>

      {!showSidebar && (
        <button className="toggle-btn floating" onClick={() => setShowSidebar(true)}>▶</button>
      )}

      {/* Main Chat */}
      <div className="chat-area">
        <header className="chat-header">
          <h1>🤖 AI Agent</h1>
          <span className="header-subtitle">
            Calculator · Web Search · Weather · Code
          </span>
        </header>

        <div className="messages">
          {messages.length === 0 && (
            <div className="welcome">
              <div className="welcome-icon">🤖</div>
              <h2>AI Agent with Tools</h2>
              <p>I can search the web, calculate, check weather, and run code.</p>
              <div className="example-prompts">
                <span>Try:</span>
                <button onClick={() => setInput("What's the weather in Dhaka?")}>
                  🌤️ Weather in Dhaka
                </button>
                <button onClick={() => setInput("Search for latest AI news 2024")}>
                  🔍 Latest AI news
                </button>
                <button onClick={() => setInput("Calculate (342 * 17) / sqrt(256)")}>
                  🧮 Complex math
                </button>
                <button onClick={() => setInput("Run a Python script to generate the first 20 Fibonacci numbers")}>
                  🐍 Fibonacci series
                </button>
              </div>
            </div>
          )}

          {messages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>
              <div className="message-avatar">
                {msg.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content">
                {msg.role === 'assistant' ? (
                  <div className="assistant-content">{renderContent(msg.content)}</div>
                ) : (
                  <p>{msg.content}</p>
                )}
              </div>
            </div>
          ))}

          {/* Tool execution steps */}
          {currentSteps.length > 0 && (
            <div className="tool-steps">
              {currentSteps.map((step, i) => (
                <div key={i} className={`tool-step ${step.status}`}>
                  <span className="tool-icon">{toolIcons[step.tool] || '🔧'}</span>
                  <span className="tool-label">{toolLabels[step.tool] || step.tool}</span>
                  <span className="tool-input">{step.input}</span>
                  {step.status === 'running' && <span className="tool-spinner">⏳</span>}
                  {step.status === 'done' && <span className="tool-done">✅</span>}
                </div>
              ))}
            </div>
          )}

          {loading && messages[messages.length -1]?.role === 'user' && (
            <div className="message assistant">
              <div className="message-avatar">🤖</div>
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>

        {/* Input */}
        <div className="input-area">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything — I can search, calculate, check weather, and run code..."
            disabled={loading}
          />
          <button className="send-btn" onClick={sendMessage} disabled={!input.trim() || loading}>
            {loading ? '⏳' : '➤'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
