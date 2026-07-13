import { apiSlice } from "../../api/apiSlice";
import type { ChatResponse } from "../../types";

interface SendMessageArgs {
  session_id: string;
  rep_id: string;
  message: string;
}

export const chatApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    sendChatMessage: builder.mutation<ChatResponse, SendMessageArgs>({
      query: (body) => ({
        url: "/chat/agent",
        method: "POST",
        body,
      }),
      invalidatesTags: ["Interaction"],
    }),
  }),
});

export const { useSendChatMessageMutation } = chatApi;
