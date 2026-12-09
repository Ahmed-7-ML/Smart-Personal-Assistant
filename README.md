
# Smart Personal Assistant

Tool-calling AI agent (Groq `openai/gpt-oss-20b` or local Ollama) with a FastAPI backend
and a React (Vite) frontend.

```
React (Vite, :5173)  --/api/*-->  FastAPI (:8000)  -->  ToolCallingAgent  -->  LLM + tools
```

## Setup

```bash
uv sync
cp .env.example .env            # add GROQ_API_KEY  (or set PROVIDER=ollama)
cd frontend && npm install && cd ..
```

## Run (development, 2 terminals)

```bash
# terminal 1 - backend  (docs: http://localhost:8000/docs)
uv run uvicorn assistant.api.main:create_app --factory --reload --port 8000

# terminal 2 - frontend (open http://localhost:5173)
cd frontend && npm run dev
```

## Run (single server)

```bash
cd frontend && npm run build && cd ..
uv run uvicorn assistant.api.main:create_app --factory --port 8000
# open http://localhost:8000  (FastAPI serves frontend/dist)
```

## CLI (no web)

```bash
uv run assistant
```

## Tests

```bash
uv run pytest
```

## API

| Method | Path                   | Purpose                                                             |
| ------ | ---------------------- | ------------------------------------------------------------------- |
| POST   | `/api/chat`          | `{message, session_id?}` -> `{session_id, reply, tool_calls[]}` |
| DELETE | `/api/sessions/{id}` | forget a conversation                                               |
| GET    | `/api/tools`         | list available tools                                                |
| GET    | `/api/health`        | status + provider/model                                             |

## Layout

```
src/assistant/
  agent.py      agent loop (+ run_detailed for the API)
  factory.py    builds the LLM once, agents on demand
  api/          FastAPI: main.py (app), routes.py, models.py, sessions.py
  tools/        one file per tool domain; registry in __init__.py
frontend/src/
  api.js        the only file that talks to the backend
  hooks/useChat.js   chat state
  components/   MessageList, Message, ToolCalls, ChatInput
```
