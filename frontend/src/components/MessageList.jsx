import { useEffect, useRef } from "react";
import Message from "./Message.jsx";

const SUGGESTIONS = [
  "Say hello to Amr",
  "I have $1,000 growing 5% monthly. How much after 12 months?",
  "I weigh 90 kg and I'm 1.5 m tall. What's my weight category?",
  "What's today's date?",
];

export default function MessageList({ messages, loading, onSuggestion }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="messages">
      {messages.length === 0 && (
        <div className="empty">
          <h2>How can I help?</h2>
          <div className="suggestions">
            {SUGGESTIONS.map((s) => (
              <button key={s} onClick={() => onSuggestion(s)}>
                {s}
              </button>
            ))}
          </div>
        </div>
      )}
      {messages.map((m) => (
        <Message key={m.id} message={m} />
      ))}
      {loading && (
        <div className="message assistant">
          <div className="bubble typing">Thinking…</div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}
