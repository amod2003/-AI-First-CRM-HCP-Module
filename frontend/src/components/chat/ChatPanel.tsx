import { useEffect, useRef } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { DEMO_REP_ID } from "../../constants";
import { addAssistantMessage, addUserMessage, setSending } from "../../features/chatAssistant/chatSlice";
import { useSendChatMessageMutation } from "../../features/chatAssistant/chatApi";
import { hydrateFromInteraction } from "../../features/interactionForm/interactionFormSlice";
import ChatInput from "./ChatInput";
import ChatMessageBubble from "./ChatMessageBubble";

export default function ChatPanel() {
  const dispatch = useAppDispatch();
  const { sessionId, messages, isSending } = useAppSelector((state) => state.chat);
  const [sendChatMessage] = useSendChatMessageMutation();
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  async function handleSend(message: string) {
    dispatch(addUserMessage(message));
    dispatch(setSending(true));
    try {
      const response = await sendChatMessage({
        session_id: sessionId,
        rep_id: DEMO_REP_ID,
        message,
      }).unwrap();
      dispatch(addAssistantMessage({ content: response.reply, toolCalls: response.tool_calls }));
      if (response.interaction) {
        dispatch(hydrateFromInteraction(response.interaction));
      }
    } catch {
      dispatch(
        addAssistantMessage({
          content: "Sorry, something went wrong reaching the assistant. Please try again.",
          toolCalls: [],
        }),
      );
    } finally {
      dispatch(setSending(false));
    }
  }

  return (
    <div className="flex h-full flex-col">
      <div>
        <h2 className="text-sm font-semibold text-slate-900">AI Assistant</h2>
        <p className="text-xs text-slate-500">Log interaction via chat</p>
      </div>

      <div ref={scrollRef} className="mt-3 flex-1 space-y-3 overflow-y-auto">
        {messages.length === 0 && (
          <p className="text-xs text-slate-400">
            Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive
            sentiment, shared brochure") or ask for help.
          </p>
        )}
        {messages.map((message) => (
          <ChatMessageBubble key={message.id} message={message} />
        ))}
        {isSending && <p className="text-xs text-slate-400">AI is thinking...</p>}
      </div>

      <ChatInput onSend={handleSend} isSending={isSending} />
    </div>
  );
}
