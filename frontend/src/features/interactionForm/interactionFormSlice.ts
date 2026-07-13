import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

import type { Hcp, Interaction, InteractionMaterialUsage, InteractionType, Sentiment } from "../../types";

export interface InteractionFormState {
  hcp: Hcp | null;
  interactionType: InteractionType;
  date: string;
  time: string;
  attendees: string[];
  topicsDiscussed: string;
  materials: InteractionMaterialUsage[];
  sentiment: Sentiment;
  outcomes: string;
  followUpActions: string;
  aiSuggestedFollowUps: string[];
  lastSavedInteractionId: string | null;
  syncedFromChat: boolean;
}

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

const initialState: InteractionFormState = {
  hcp: null,
  interactionType: "meeting",
  date: today(),
  time: "",
  attendees: [],
  topicsDiscussed: "",
  materials: [],
  sentiment: "neutral",
  outcomes: "",
  followUpActions: "",
  aiSuggestedFollowUps: [],
  lastSavedInteractionId: null,
  syncedFromChat: false,
};

const interactionFormSlice = createSlice({
  name: "interactionForm",
  initialState,
  reducers: {
    setHcp(state, action: PayloadAction<Hcp | null>) {
      state.hcp = action.payload;
      state.syncedFromChat = false;
    },
    setInteractionType(state, action: PayloadAction<InteractionType>) {
      state.interactionType = action.payload;
    },
    setDate(state, action: PayloadAction<string>) {
      state.date = action.payload;
    },
    setTime(state, action: PayloadAction<string>) {
      state.time = action.payload;
    },
    setAttendees(state, action: PayloadAction<string[]>) {
      state.attendees = action.payload;
    },
    setTopicsDiscussed(state, action: PayloadAction<string>) {
      state.topicsDiscussed = action.payload;
    },
    addMaterialUsage(state, action: PayloadAction<InteractionMaterialUsage>) {
      const exists = state.materials.some((m) => m.material.id === action.payload.material.id);
      if (!exists) state.materials.push(action.payload);
    },
    removeMaterialUsage(state, action: PayloadAction<string>) {
      state.materials = state.materials.filter((m) => m.material.id !== action.payload);
    },
    setMaterialQuantity(state, action: PayloadAction<{ materialId: string; quantity: number | null }>) {
      const usage = state.materials.find((m) => m.material.id === action.payload.materialId);
      if (usage) usage.quantity = action.payload.quantity;
    },
    setSentiment(state, action: PayloadAction<Sentiment>) {
      state.sentiment = action.payload;
    },
    setOutcomes(state, action: PayloadAction<string>) {
      state.outcomes = action.payload;
    },
    setFollowUpActions(state, action: PayloadAction<string>) {
      state.followUpActions = action.payload;
    },
    acceptSuggestedFollowUp(state, action: PayloadAction<string>) {
      const suggestion = action.payload;
      state.followUpActions = state.followUpActions
        ? `${state.followUpActions}\n${suggestion}`
        : suggestion;
      state.aiSuggestedFollowUps = state.aiSuggestedFollowUps.filter((s) => s !== suggestion);
    },
    resetForm() {
      return { ...initialState, date: today() };
    },
    hydrateFromInteraction(state, action: PayloadAction<Interaction>) {
      const interaction = action.payload;
      state.hcp = interaction.hcp;
      state.interactionType = interaction.interaction_type;
      state.date = interaction.date;
      state.time = interaction.time ?? "";
      state.attendees = interaction.attendees;
      state.topicsDiscussed = interaction.topics_discussed ?? "";
      state.materials = interaction.materials;
      state.sentiment = interaction.sentiment;
      state.outcomes = interaction.outcomes ?? "";
      state.followUpActions = interaction.follow_up_actions ?? "";
      state.aiSuggestedFollowUps = interaction.ai_suggested_follow_ups;
      state.lastSavedInteractionId = interaction.id;
      state.syncedFromChat = true;
    },
  },
});

export const {
  setHcp,
  setInteractionType,
  setDate,
  setTime,
  setAttendees,
  setTopicsDiscussed,
  addMaterialUsage,
  removeMaterialUsage,
  setMaterialQuantity,
  setSentiment,
  setOutcomes,
  setFollowUpActions,
  acceptSuggestedFollowUp,
  resetForm,
  hydrateFromInteraction,
} = interactionFormSlice.actions;

export default interactionFormSlice.reducer;
