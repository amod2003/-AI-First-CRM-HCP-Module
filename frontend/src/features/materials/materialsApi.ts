import { apiSlice } from "../../api/apiSlice";
import type { Material, MaterialType } from "../../types";

export const materialsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    searchMaterials: builder.query<Material[], { search?: string; type?: MaterialType } | void>({
      query: (args) => ({
        url: "/materials",
        params: args ?? undefined,
      }),
      providesTags: ["Material"],
    }),
  }),
});

export const { useSearchMaterialsQuery } = materialsApi;
