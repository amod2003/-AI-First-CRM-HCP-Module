import { configureStore } from "@reduxjs/toolkit";

import { apiSlice } from "../api/apiSlice";
import interactionFormReducer from "../features/interactionForm/interactionFormSlice";

export const store = configureStore({
  reducer: {
    [apiSlice.reducerPath]: apiSlice.reducer,
    interactionForm: interactionFormReducer,
  },
  middleware: (getDefaultMiddleware) => getDefaultMiddleware().concat(apiSlice.middleware),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
