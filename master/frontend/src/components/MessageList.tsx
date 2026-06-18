import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatMessage } from "../App";

export function MessageList({ messages }: { messages: ChatMessage[] }) {
  if (messages.length === 0) {
    return (
      <div className="empty">
        <p>Ask me anything about your meetings, e.g.</p>
        <ul>
          <li>How many meetings are scheduled in March?</li>
          <li>List all meetings with Alice Johnson.</li>
          <li>What is the average meeting duration?</li>
          <li>Show me cancelled meetings.</li>
        </ul>
      </div>
    );
  }
  return (
    <>
      {messages.map((m, i) => (
        <div key={i} className={`bubble ${m.role}`}>
          {m.role === "bot" ? (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
          ) : (
            m.content
          )}
        </div>
      ))}
    </>
  );
}
