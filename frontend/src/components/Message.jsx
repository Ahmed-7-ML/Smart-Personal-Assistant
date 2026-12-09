import ToolCalls from "./ToolCalls.jsx";

export default function Message({ message }) {
  return (
    <div className={`message ${message.role}`}>
      <div className="bubble">
        {message.content}
        {message.role === "assistant" && <ToolCalls calls={message.toolCalls} />}
      </div>
    </div>
  );
}
