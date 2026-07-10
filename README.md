# AI Agent 🤖

**Multi-tool AI Agent with Tool Calling, Web Search, Memory & Multi-step Execution** — Powered by LangChain + GPT-4o-mini + FastAPI + React.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![React](https://img.shields.io/badge/React-18-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)

---

## 🖼️ Screenshots

> 💡 Run with `docker-compose up` and capture screenshots to replace these placeholders.

| Agent Interface | Tool Execution |
|:---:|:---:|
| ![Chat](screenshots/chat.png) | ![Tools](screenshots/tools.png) |

---

## 🎨 UI Design

### Agent Interface — Welcome Screen
```
┌──────────────┬─────────────────────────────────────────────┐
│  💬 Chats    │  🤖 AI Agent                                 │
│  ─────────── │  Calculator · Web Search · Weather · Code    │
│     [+]      │─────────────────────────────────────────────│
│              │                                             │
│  No          │              🤖                              │
│  conversations│         AI Agent with Tools                 │
│  yet         │                                             │
│              │   I can search the web, calculate,           │
│  ◀           │   check weather, and run code.               │
│              │                                             │
│              │   Try:                                       │
│              │   [🌤️ Weather in Dhaka]    [🔍 Latest AI    │
│              │    news] [🧮 Complex math]  [🐍 Fibonacci]  │
│              │                                             │
│              ├──────────────────────────────────────────────│
│              │  [Ask anything — I can search, calculate...] ➤│
└──────────────┴─────────────────────────────────────────────┘
```

### Agent Interface — In Action
```
┌──────────────┬─────────────────────────────────────────────┐
│  💬 Chats    │  🤖 AI Agent                                 │
│  ─────────── │─────────────────────────────────────────────│
│  📝 Weather  │  👤 What's the weather in Dhaka?              │
│  in Dhaka    │                                             │
│              │  🤖 Let me check the current weather...      │
│  📝 Latest   │                                             │
│  AI news     │  [🌤️ Weather    input: "Dhaka"     ✅]       │
│              │                                             │
│  📝 Fibonacci│  🌤️ Weather in Dhaka, BD                     │
│              │  • Temperature: 32°C (feels like 35°C)      │
│  📝 Calculate│  • Condition: ⛅ Partly cloudy                │
│  compound   │  • Humidity: 68%                              │
│  interest   │  • Wind Speed: 12 km/h                        │
│              │                                             │
│              ├──────────────────────────────────────────────│
│              │  [Ask anything...]                        ➤ │
└──────────────┴─────────────────────────────────────────────┘
```

### Tool Execution Bar
```
┌──────────────────────────────────────────────────────────┐
│  🧮 Calculator  "850 * 0.15"  ✅                         │
│  🔍 Web Search  "latest AI news 2024"  ✅                 │
│  🌤️ Weather     "Dhaka"  ✅                               │
│  🐍 Code        "fibonacci(20)"  ✅                       │
└──────────────────────────────────────────────────────────┘
```

### Design System

| Element | Style |
|---------|-------|
| **Background** | Dark `#0f172a` |
| **Sidebar** | `#1e293b` conversation list |
| **User Message** | Indigo `#6366f1` right |
| **Agent Message** | `#1e293b` left with markdown |
| **Tool Steps** | Pills `#1e293b` with tool emoji + status |
| **Tool Running** | Blue border + spinner `⏳` |
| **Tool Done** | Green border + `✅` checkmark |
| **Example Prompts** | Pill buttons `#1e293b` hover glow |
| **Code Blocks** | `#0f172a` bg, `#a5b4fc` text |
| **Links** | `#a5b4fc` underlined |
| **Typing** | 3-dot bounce animation |

---

## ✨ Features

- 🧮 **Calculator** — Safe math evaluation (sin, cos, sqrt, factorial, etc.)
- 🔍 **Web Search** — Real-time search via Tavily API (with DuckDuckGo fallback)
- 🌤️ **Weather** — Current weather for any city worldwide (Open-Meteo, free, no API key)
- 🐍 **Code Execution** — Sandboxed Python execution for data analysis
- 🧠 **Conversation Memory** — Multi-turn context persists across sessions
- 🔄 **Multi-step Execution** — Complex tasks broken into sequential tool calls
- 📡 **Streaming Responses** — Real-time SSE streaming with live tool-use visibility
- 🐳 **Docker Compose** — One-command deployment
- 🎨 **Modern UI** — Dark-themed React frontend with conversation management

---

## 🏗️ Architecture

```
┌──────────────────┐        SSE Stream        ┌────────────────────┐
│   React Frontend │ ◄──────────────────────► │   FastAPI Backend   │
│    (port 3000)   │        REST API          │    (port 8000)      │
└──────────────────┘                          └─────────┬──────────┘
                                                        │
                                           ┌────────────┼────────────────┐
                                           │            │                │
                                      ┌────▼───┐  ┌────▼────┐  ┌───────▼──────┐
                                      │ LangChain│ │ GPT-4o  │  │  Tool System │
                                      │  Agent   │ │  -mini  │  │              │
                                      └─────────┘  └─────────┘  │ • Calculator │
                                                                 │ • Web Search │
                                                                 │ • Weather    │
                                                                 │ • Code Exec  │
                                                                 └──────────────┘
```

### Tools

| Tool | Provider | API Key | Description |
|------|----------|---------|-------------|
| `calculator` | Built-in | None | Safe math expression evaluation |
| `search_web` | Tavily / DuckDuckGo | Optional | Real-time web search |
| `weather` | Open-Meteo | None | Free worldwide weather data |
| `run_python` | Built-in | None | Sandboxed Python code execution |

---

## 🚀 Quick Start

### Prerequisites
- **Docker** & **Docker Compose**
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- (Optional) **Tavily API Key** ([Get free key](https://tavily.com)) — for enhanced web search

### Option 1: Docker (Recommended)

```bash
git clone https://github.com/showab/ai-agent.git
cd ai-agent

export OPENAI_API_KEY=sk-your-key-here
export TAVILY_API_KEY=tvly-your-key-here  # optional

docker-compose up --build

# Open http://localhost:3000
```

### Option 2: Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "OPENAI_API_KEY=sk-your-key" > .env
echo "TAVILY_API_KEY=tvly-your-key" >> .env  # optional

uvicorn app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
echo "REACT_APP_API_URL=http://localhost:8000" > .env
npm start
```

---

## 📡 API Reference

### `POST /agent/run`
Execute a single agent query.
```json
Request:  { "message": "What's 15% of 850?", "conversation_id": "optional-uuid" }
Response: {
  "answer": "15% of 850 is 127.5",
  "conversation_id": "abc-123",
  "intermediate_steps": [
    { "tool": "calculator", "input": "850 * 0.15", "output": "Result: 127.5" }
  ]
}
```

### `POST /agent/stream`
Stream agent execution with live tool-use visibility via SSE.

### `GET /conversations`
List all saved conversations.

### `GET /conversations/{id}`
Get full message history of a conversation.

### `DELETE /conversations/{id}`
Delete a conversation and its memory.

---

## 🧪 Testing

```bash
# Backend
cd backend
pip install pytest httpx
python -m pytest ../tests/ -v

# Frontend
cd frontend
npm test
```

---

## 📁 Project Structure

```
ai-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app & routes
│   │   ├── services/
│   │   │   └── agent.py         # LangChain agent with tools + memory
│   │   └── tools/
│   │       ├── calculator.py    # Safe math evaluation
│   │       ├── web_search.py    # Tavily + DuckDuckGo search
│   │       ├── weather.py       # Open-Meteo weather
│   │       └── code_executor.py # Sandboxed Python
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.js               # Chat UI + tool execution display
│   │   └── App.css
│   └── Dockerfile
├── tests/
│   └── test_api.py
├── docker-compose.yml
└── README.md
```

---

## 🔧 Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | OpenAI API key for GPT-4o-mini |
| `TAVILY_API_KEY` | ❌ No | Tavily API key (falls back to DuckDuckGo) |
| `REACT_APP_API_URL` | ❌ No | Backend URL (default: `http://localhost:8000`) |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Agent Framework** | LangChain (`create_openai_tools_agent`) |
| **LLM** | GPT-4o-mini (OpenAI) |
| **Backend** | FastAPI (Python 3.11) |
| **Frontend** | React 18 |
| **Web Search** | Tavily API / DuckDuckGo |
| **Weather** | Open-Meteo (free, no API key) |
| **Containerization** | Docker + Docker Compose |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) file.

---

## 🙋‍♂️ Author

**Showab Ahammad** — [GitHub](https://github.com/showab) | [LinkedIn](https://linkedin.com/in/YOUR_PROFILE)

---

⭐ Star the repo if you find this useful!
