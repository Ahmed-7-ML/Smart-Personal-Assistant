import { useCallback, useRef, useState } from "react";
import { resetSession, sendMessage } from "../api.js";

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sessionId = useRef(null); // server-side conversation id
  const busy = useRef(false); // blocks double-sends (state updates are async)
  const counter = useRef(0);
  const nextId = () => ++counter.current;

  const send = useCallback(async (text) => {
    const content = text.trim();
    if (!content || busy.current) return;

    busy.current = true;
    setError(null);
    setLoading(true);
    setMessages((prev) => [...prev, { id: nextId(), role: "user", content }]);

    try {
      const data = await sendMessage(content, sessionId.current);
      sessionId.current = data.session_id;
      setMessages((prev) => [
        ...prev,
        { id: nextId(), role: "assistant", content: data.reply, toolCalls: data.tool_calls },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      busy.current = false;
      setLoading(false);
    }
  }, []);

  const newChat = useCallback(async () => {
    const id = sessionId.current;
    sessionId.current = null;
    setMessages([]);
    setError(null);
    if (id) {
      try {
        await resetSession(id); // free server memory; failure is harmless
      } catch {
        /* ignore */
      }
    }
  }, []);

  return { messages, loading, error, send, newChat };
}
