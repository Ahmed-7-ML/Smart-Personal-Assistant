import logging
from fastapi import APIRouter, HTTPException, Request, Response, status

from ..tools import ALL_TOOLS
from .models import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    ToolCallInfo,
    ToolDescription,
)

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    s = request.app.state.settings
    model = s.groq_model if s.provider == "groq" else s.ollama_model
    return HealthResponse(status="ok", provider=s.provider, model=model)

@router.get("/tools", response_model=list[ToolDescription])
def list_tools() -> list[ToolDescription]:
    return [ToolDescription(name=t.name, description=t.description) for t in ALL_TOOLS]

# Plain `def` (not async): the agent is blocking, so FastAPI runs it in a worker thread
# and the event loop stays free for other requests.
@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request) -> ChatResponse:
    session_id, session = request.app.state.sessions.get_or_create(
        req.session_id)
    with session.lock:
        try:
            result = session.agent.run_detailed(req.message)
        except Exception:
            logger.exception("Agent failed (session=%s)", session_id)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The language model request failed. Please try again.",
            )
    return ChatResponse(
        session_id=session_id,
        reply=result.reply,
        tool_calls=[ToolCallInfo(**vars(step)) for step in result.steps],
    )

@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(session_id: str, request: Request) -> Response:
    request.app.state.sessions.delete(session_id)          # idempotent
    return Response(status_code=status.HTTP_204_NO_CONTENT)
