import { configureStore } from "@reduxjs/toolkit";

import { apiSlice } from "../api/apiSlice";
import chatReducer from "../features/chatAssistant/chatSlice";
import interactionFormReducer from "../features/interactionForm/interactionFormSlice";

export const store = configureStore({
  reducer: {
    [apiSlice.reducerPath]: apiSlice.reducer,
    interactionForm: interactionFormReducer,
    chat: chatReducer,
  },
  middleware: (getDefaultMiddleware) => getDefaultMiddleware().concat(apiSlice.middleware),
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
