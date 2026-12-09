export default function ToolCalls({ calls }) {
  if (!calls?.length) return null;
  return (
    <div className="tool-calls">
      {calls.map((call, i) => (
        <details key={i} className={`tool-call ${call.status}`}>
          <summary>
            {call.status === "error" ? "⚠️" : "🔧"} {call.name}
          </summary>
          <div className="tool-detail">
            <div><strong>Arguments</strong></div>
            <pre>{JSON.stringify(call.args, null, 2)}</pre>
            <div><strong>Result</strong></div>
            <pre>{call.result}</pre>
          </div>
        </details>
      ))}
    </div>
  );
}
