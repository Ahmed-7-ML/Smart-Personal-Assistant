"""In-memory session store: one agent (= one conversation memory) per session id."""
import threading
import uuid
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, field

from ..agent import ToolCallingAgent

@dataclass
class Session:
    agent: ToolCallingAgent
    # 1 request at a time per chat
    lock: threading.Lock = field(default_factory=threading.Lock)

class SessionStore:
    def __init__(self, agent_factory: Callable[[], ToolCallingAgent], max_sessions: int = 100):
        self._factory = agent_factory
        self._max = max_sessions
        self._sessions: OrderedDict[str, Session] = OrderedDict()
        self._lock = threading.Lock()

    def get_or_create(self, session_id: str | None) -> tuple[str, Session]:
        with self._lock:
            if session_id and session_id in self._sessions:
                # mark as recently used
                self._sessions.move_to_end(session_id)
                return session_id, self._sessions[session_id]

            sid = session_id or uuid.uuid4().hex
            session = Session(agent=self._factory())
            self._sessions[sid] = session
            while len(self._sessions) > self._max:           # evict least recently used
                self._sessions.popitem(last=False)
            return sid, session

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

    def __len__(self) -> int:
        return len(self._sessions)
