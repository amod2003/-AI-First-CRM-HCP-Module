import { useState } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setTopicsDiscussed } from "../../features/interactionForm/interactionFormSlice";
import Button from "../common/Button";
import ConsentModal from "../common/ConsentModal";

export default function TopicsDiscussedField() {
  const dispatch = useAppDispatch();
  const topics = useAppSelector((state) => state.interactionForm.topicsDiscussed);
  const [consentOpen, setConsentOpen] = useState(false);
  const [transcriptMode, setTranscriptMode] = useState(false);
  const [transcript, setTranscript] = useState("");

  function summarizeTranscript() {
    // NOTE: voice capture/transcription itself is out of scope for this take-home — this
    // simulates the consent-gated flow by taking a pasted transcript and folding it into
    // Topics Discussed. A production version would transcribe audio and summarize via the
    // agent's LLM, the same way the chat assistant does for free-text interaction logging.
    if (transcript.trim()) {
      dispatch(setTopicsDiscussed(topics ? `${topics}\n${transcript.trim()}` : transcript.trim()));
    }
    setTranscript("");
    setTranscriptMode(false);
  }

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Topics Discussed</label>
      <textarea
        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        rows={3}
        placeholder="Enter key discussion points..."
        value={topics}
        onChange={(e) => dispatch(setTopicsDiscussed(e.target.value))}
      />

      {transcriptMode ? (
        <div className="mt-2 space-y-2 rounded-md border border-slate-200 bg-slate-50 p-2">
          <textarea
            className="w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
            rows={3}
            placeholder="Paste voice note transcript..."
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
          />
          <div className="flex justify-end gap-2">
            <Button variant="ghost" onClick={() => setTranscriptMode(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={summarizeTranscript}>
              Summarize into Topics
            </Button>
          </div>
        </div>
      ) : (
        <Button variant="secondary" className="mt-2" onClick={() => setConsentOpen(true)}>
          Summarize from Voice Note (Requires Consent)
        </Button>
      )}

      <ConsentModal
        open={consentOpen}
        title="Voice note consent"
        description="This will process a transcript of your voice note to summarize it into Topics Discussed. Continue?"
        onConfirm={() => {
          setConsentOpen(false);
          setTranscriptMode(true);
        }}
        onCancel={() => setConsentOpen(false)}
      />
    </div>
  );
}
