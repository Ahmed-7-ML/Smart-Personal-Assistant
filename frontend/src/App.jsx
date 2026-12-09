import { useEffect, useState } from "react";
import { getHealth } from "./api.js";
import ChatInput from "./components/ChatInput.jsx";
import MessageList from "./components/MessageList.jsx";
import { useChat } from "./hooks/useChat.js";

export default function App() {
  const { messages, loading, error, send, newChat } = useChat();
  const [health, setHealth] = useState(null);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(null));
  }, []);

  return (
    <div className="app">
      <header>
        <div>
          <h1>Smart Personal Assistant</h1>
          <small className={health ? "online" : "offline"}>
            {health ? `● ${health.provider} · ${health.model}` : "● backend offline"}
          </small>
        </div>
        <button className="secondary" onClick={newChat} disabled={loading}>
          New chat
        </button>
      </header>

      <MessageList messages={messages} loading={loading} onSuggestion={send} />

      {error && <div className="error">{error}</div>}
      <ChatInput onSend={send} disabled={loading} />
    </div>
  );
}
