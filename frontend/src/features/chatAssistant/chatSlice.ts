import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import type { ChatMessageUI, ToolCallResult } from "../../types";

export interface ChatState {
  sessionId: string;
  messages: ChatMessageUI[];
  isSending: boolean;
}

const initialState: ChatState = {
  sessionId: crypto.randomUUID(),
  messages: [],
  isSending: false,
};

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addUserMessage(state, action: PayloadAction<string>) {
      state.messages.push({ id: crypto.randomUUID(), role: "user", content: action.payload });
    },
    addAssistantMessage(state, action: PayloadAction<{ content: string; toolCalls: ToolCallResult[] }>) {
      state.messages.push({
        id: crypto.randomUUID(),
        role: "assistant",
        content: action.payload.content,
        toolCalls: action.payload.toolCalls,
      });
    },
    setSending(state, action: PayloadAction<boolean>) {
      state.isSending = action.payload;
    },
  },
});

export const { addUserMessage, addAssistantMessage, setSending } = chatSlice.actions;
export default chatSlice.reducer;
