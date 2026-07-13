import { apiSlice } from "../../api/apiSlice";
import type { Hcp, Interaction } from "../../types";

export const hcpsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    searchHcps: builder.query<Hcp[], string | void>({
      query: (search) => ({
        url: "/hcps",
        params: search ? { search } : undefined,
      }),
      providesTags: ["Hcp"],
    }),
    getHcpInteractions: builder.query<Interaction[], string>({
      query: (hcpId) => `/hcps/${hcpId}/interactions`,
      providesTags: ["Interaction"],
    }),
  }),
});

export const { useSearchHcpsQuery, useGetHcpInteractionsQuery } = hcpsApi;
