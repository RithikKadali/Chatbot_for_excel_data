import { useEffect, useRef, useState } from "react";
import { clearChat, sendMessage } from "./api/chatClient";
import { MessageList } from "./components/MessageList";
import { Composer } from "./components/Composer";

export interface ChatMessage {
  role: "user" | "bot";
  content: string;
}

export default function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [chatId, setChatId] = useState<string | undefined>(undefined);
  const [busy, setBusy] = useState(false);
  const scrollerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollerRef.current?.scrollTo({ top: scrollerRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const handleSend = async (text: string) => {
    setMessages((m) => [...m, { role: "user", content: text }]);
    setBusy(true);
    try {
      const res = await sendMessage({ chat_id: chatId, message: text });
      setChatId(res.chat_id);
      setMessages((m) => [...m, { role: "bot", content: res.reply }]);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setMessages((m) => [...m, { role: "bot", content: `**Error:** ${msg}` }]);
    } finally {
      setBusy(false);
    }
  };

  const handleNewChat = async () => {
    if (chatId) {
      try {
        await clearChat(chatId);
      } catch {
        /* ignore */
      }
    }
    setChatId(undefined);
    setMessages([]);
  };

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>Meetings Chatbot</h1>
          <span className="sub">LangChain · Azure OpenAI · FastAPI</span>
        </div>
        <button
          className="new-chat"
          onClick={handleNewChat}
          disabled={busy || messages.length === 0}
        >
          New chat
        </button>
      </header>
      <div className="messages" ref={scrollerRef}>
        <MessageList messages={messages} />
        {busy && <div className="bubble bot">Thinking…</div>}
      </div>
      <Composer onSend={handleSend} disabled={busy} />
    </div>
  );
}
