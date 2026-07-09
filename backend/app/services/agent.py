"""
AI Agent Service — LangChain-based agent with tools, memory, and multi-step execution.
"""

import os
import json
import uuid
import asyncio
from typing import Dict, List, Optional, AsyncGenerator
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferWindowMemory
from langchain.schema import SystemMessage, HumanMessage, AIMessage

from app.tools.calculator import calculate
from app.tools.web_search import web_search
from app.tools.weather import get_weather
from app.tools.code_executor import execute_python

load_dotenv()

MEMORY_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "agent_memory")


class AgentService:
    """Core AI Agent with tools, memory, and streaming."""

    def __init__(self):
        os.makedirs(MEMORY_DIR, exist_ok=True)
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, streaming=True)
        self._conversations: Dict[str, List[Dict]] = {}

    # ── Tool definitions ──

    @staticmethod
    @tool
    def calculator(expression: str) -> str:
        """Evaluate a mathematical expression. Use for any math, arithmetic, or calculation.
        Input: a math expression like '2 + 3 * 4', 'sqrt(16)', 'sin(pi/2)'.
        Returns the computed result."""
        return calculate(expression)

    @staticmethod
    @tool
    async def search_web(query: str) -> str:
        """Search the web for real-time information. Use for current events, facts,
        news, or any information beyond your training data.
        Input: a search query string.
        Returns formatted search results with titles and URLs."""
        return await web_search(query)

    @staticmethod
    @tool
    async def weather(city: str) -> str:
        """Get current weather for any city in the world. Use when asked about weather,
        temperature, or climate conditions.
        Input: city name (e.g., 'Dhaka', 'London', 'New York').
        Returns temperature, humidity, wind, and conditions."""
        return await get_weather(city)

    @staticmethod
    @tool
    def run_python(code: str) -> str:
        """Execute Python code safely and return the output. Use for data analysis,
        computations, or testing small code snippets.
        Input: valid Python code as a string.
        Returns stdout output or error message."""
        return execute_python(code)

    # ── System Prompt ──

    SYSTEM_PROMPT = """You are an advanced AI Agent with tool-calling capabilities. You can:

1. **Calculator** — Solve math problems, from simple arithmetic to complex equations
2. **Search Web** — Look up real-time information, current events, and facts
3. **Weather** — Get current weather for any city worldwide
4. **Run Python** — Execute Python code for data analysis or computations

Guidelines:
- Think step by step. Break complex tasks into smaller steps.
- Use tools when you need real-time data, calculations, or code execution.
- ALWAYS cite your sources when using web search results.
- If a tool returns an error, try an alternative approach or explain the issue.
- Be conversational and helpful. Use emojis occasionally.
- Format responses with Markdown for readability.
- For multi-step tasks, explain what you're doing at each step.

You are friendly, precise, and efficient. Respond in the same language the user writes in."""

    # ── Agent Setup ──

    def _create_agent(self, conversation_id: str) -> AgentExecutor:
        """Create a fresh agent executor with tools."""
        tools = [self.calculator, self.search_web, self.weather, self.run_python]

        prompt = ChatPromptTemplate.from_messages([
            ("system", self.SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        agent = create_openai_tools_agent(self.llm, tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10,
            early_stopping_method="generate",
        )

    def _load_memory(self, conversation_id: str) -> ConversationBufferWindowMemory:
        """Load conversation history from disk."""
        memory = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=True,
            k=20,  # remember last 20 messages
        )

        os.makedirs(MEMORY_DIR, exist_ok=True)
        mem_file = os.path.join(MEMORY_DIR, f"{conversation_id}.json")

        if os.path.exists(mem_file):
            try:
                with open(mem_file, 'r') as f:
                    msgs = json.load(f)
                for msg in msgs:
                    if msg["role"] == "user":
                        memory.chat_memory.add_user_message(msg["content"])
                    elif msg["role"] == "assistant":
                        memory.chat_memory.add_ai_message(msg["content"])
            except Exception:
                pass

        return memory

    def _save_memory(self, conversation_id: str, user_msg: str, assistant_msg: str):
        """Persist conversation to disk."""
        mem_file = os.path.join(MEMORY_DIR, f"{conversation_id}.json")
        history = []

        if os.path.exists(mem_file):
            try:
                with open(mem_file, 'r') as f:
                    history = json.load(f)
            except Exception:
                history = []

        history.append({"role": "user", "content": user_msg})
        history.append({"role": "assistant", "content": assistant_msg})

        # Keep last 50 messages (25 exchanges)
        history = history[-100:]

        with open(mem_file, 'w') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

    # ── Public API ──

    async def run(self, message: str, conversation_id: Optional[str] = None) -> Dict:
        """Execute a single agent run synchronously."""
        cid = conversation_id or str(uuid.uuid4())
        agent = self._create_agent(cid)
        memory = self._load_memory(cid)

        chat_history = memory.load_memory_variables({}).get("chat_history", [])

        try:
            result = await agent.ainvoke({
                "input": message,
                "chat_history": chat_history,
            })

            answer = result.get("output", "I couldn't process that request.")
            self._save_memory(cid, message, answer)

            return {
                "answer": answer,
                "conversation_id": cid,
                "intermediate_steps": [
                    {
                        "tool": step[0].tool,
                        "input": step[0].tool_input,
                        "output": step[1][:500] if step[1] else "",
                    }
                    for step in result.get("intermediate_steps", [])
                ],
            }

        except Exception as e:
            error_msg = f"Agent error: {str(e)}"
            self._save_memory(cid, message, error_msg)
            return {
                "answer": error_msg,
                "conversation_id": cid,
                "intermediate_steps": [],
            }

    async def run_stream(
        self, message: str, conversation_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """Stream agent response with intermediate steps."""
        cid = conversation_id or str(uuid.uuid4())
        memory = self._load_memory(cid)
        chat_history = memory.load_memory_variables({}).get("chat_history", [])

        yield json.dumps({"type": "status", "content": "🤔 Analyzing your request..."}) + "\n"

        try:
            agent = self._create_agent(cid)
            result = await agent.ainvoke({
                "input": message,
                "chat_history": chat_history,
            })

            # Send intermediate steps
            for step in result.get("intermediate_steps", []):
                tool_name = step[0].tool
                tool_input = str(step[0].tool_input)[:200]
                yield json.dumps({
                    "type": "tool_use",
                    "tool": tool_name,
                    "input": tool_input,
                }) + "\n"

            answer = result.get("output", "I couldn't process that request.")
            yield json.dumps({"type": "answer", "content": answer}) + "\n"

            self._save_memory(cid, message, answer)
            yield json.dumps({"type": "done", "conversation_id": cid}) + "\n"

        except Exception as e:
            yield json.dumps({"type": "error", "content": str(e)}) + "\n"

    def get_conversations(self) -> List[Dict]:
        """List all saved conversations."""
        convs = []
        if os.path.exists(MEMORY_DIR):
            for f in sorted(os.listdir(MEMORY_DIR), reverse=True):
                if f.endswith('.json'):
                    cid = f.replace('.json', '')
                    try:
                        with open(os.path.join(MEMORY_DIR, f), 'r') as fp:
                            msgs = json.load(fp)
                        first_msg = msgs[0]["content"][:80] if msgs else "Empty"
                        convs.append({
                            "id": cid,
                            "preview": first_msg,
                            "messages": len(msgs),
                        })
                    except Exception:
                        pass
        return convs

    def delete_conversation(self, conversation_id: str):
        """Delete a conversation from memory."""
        mem_file = os.path.join(MEMORY_DIR, f"{conversation_id}.json")
        if os.path.exists(mem_file):
            os.remove(mem_file)

    def get_conversation_history(self, conversation_id: str) -> List[Dict]:
        """Get full history of a conversation."""
        mem_file = os.path.join(MEMORY_DIR, f"{conversation_id}.json")
        if os.path.exists(mem_file):
            with open(mem_file, 'r') as f:
                return json.load(f)
        return []
