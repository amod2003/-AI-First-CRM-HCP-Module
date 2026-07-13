import { apiSlice } from "../../api/apiSlice";
import type { Interaction, InteractionCreateInput } from "../../types";

export const interactionsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    createInteraction: builder.mutation<Interaction, InteractionCreateInput>({
      query: (body) => ({
        url: "/interactions",
        method: "POST",
        body,
      }),
      invalidatesTags: ["Interaction"],
    }),
  }),
});

export const { useCreateInteractionMutation } = interactionsApi;
