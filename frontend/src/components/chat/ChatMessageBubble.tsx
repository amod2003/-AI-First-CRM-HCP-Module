import type { ChatMessageUI } from "../../types";
import ToolCallBadge from "./ToolCallBadge";

export default function ChatMessageBubble({ message }: { message: ChatMessageUI }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex flex-col ${isUser ? "items-end" : "items-start"}`}>
      <div
        className={`max-w-[85%] rounded-lg px-3 py-2 text-sm ${
          isUser ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-900"
        }`}
      >
        {message.content}
      </div>
      {message.toolCalls && message.toolCalls.length > 0 && (
        <div className="mt-1 flex flex-wrap gap-1">
          {message.toolCalls.map((tc, i) => (
            <ToolCallBadge key={`${tc.tool_name}-${i}`} toolCall={tc} />
          ))}
        </div>
      )}
    </div>
  );
}
