import { useState } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { DEMO_REP_ID } from "../../constants";
import { resetForm } from "../../features/interactionForm/interactionFormSlice";
import { useCreateInteractionMutation } from "../../features/interactionForm/interactionsApi";
import type { InteractionCreateInput } from "../../types";
import Button from "../common/Button";
import Spinner from "../common/Spinner";
import AiSuggestedFollowUps from "./AiSuggestedFollowUps";
import AttendeesField from "./AttendeesField";
import DateTimeFields from "./DateTimeFields";
import FollowUpActionsField from "./FollowUpActionsField";
import HcpSelect from "./HcpSelect";
import InteractionTypeSelect from "./InteractionTypeSelect";
import MaterialsSharedField from "./MaterialsSharedField";
import OutcomesField from "./OutcomesField";
import SamplesDistributedField from "./SamplesDistributedField";
import SentimentRadio from "./SentimentRadio";
import TopicsDiscussedField from "./TopicsDiscussedField";

export default function InteractionForm() {
  const dispatch = useAppDispatch();
  const form = useAppSelector((state) => state.interactionForm);
  const [createInteraction, { isLoading }] = useCreateInteractionMutation();
  const [status, setStatus] = useState<"idle" | "success" | "error">("idle");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.hcp) {
      setStatus("error");
      return;
    }

    const payload: InteractionCreateInput = {
      hcp_id: form.hcp.id,
      rep_id: DEMO_REP_ID,
      interaction_type: form.interactionType,
      date: form.date,
      time: form.time || null,
      attendees: form.attendees,
      topics_discussed: form.topicsDiscussed || null,
      materials: form.materials.map((m) => ({ material_id: m.material.id, quantity: m.quantity })),
      sentiment: form.sentiment,
      outcomes: form.outcomes || null,
      follow_up_actions: form.followUpActions || null,
      source: "form",
    };

    try {
      await createInteraction(payload).unwrap();
      setStatus("success");
      dispatch(resetForm());
    } catch {
      setStatus("error");
    }
  }

  return (
    <form className="space-y-4" onSubmit={handleSubmit}>
      <h2 className="text-sm font-semibold text-slate-900">Interaction Details</h2>

      {form.syncedFromChat && (
        <div className="rounded-md bg-slate-100 px-3 py-2 text-xs text-slate-600">
          Synced from AI Assistant — this interaction was already logged via chat. Submitting
          again will create a new entry; use the chat to edit it instead.
        </div>
      )}

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <HcpSelect />
        <InteractionTypeSelect />
      </div>

      <DateTimeFields />
      <AttendeesField />
      <TopicsDiscussedField />
      <MaterialsSharedField />
      <SamplesDistributedField />
      <SentimentRadio />
      <OutcomesField />
      <FollowUpActionsField />
      <AiSuggestedFollowUps />

      <div className="flex items-center gap-3 pt-2">
        <Button type="submit" disabled={isLoading}>
          {isLoading ? <Spinner /> : "Log Interaction"}
        </Button>
        {status === "success" && <span className="text-xs text-sentiment-positive">Saved.</span>}
        {status === "error" && !form.hcp && (
          <span className="text-xs text-sentiment-negative">Please select an HCP first.</span>
        )}
        {status === "error" && form.hcp && (
          <span className="text-xs text-sentiment-negative">Failed to save. Please try again.</span>
        )}
      </div>
    </form>
  );
}
