import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setSentiment } from "../../features/interactionForm/interactionFormSlice";
import type { Sentiment } from "../../types";

const OPTIONS: { value: Sentiment; label: string; dotClass: string }[] = [
  { value: "positive", label: "Positive", dotClass: "bg-sentiment-positive" },
  { value: "neutral", label: "Neutral", dotClass: "bg-sentiment-neutral" },
  { value: "negative", label: "Negative", dotClass: "bg-sentiment-negative" },
];

export default function SentimentRadio() {
  const dispatch = useAppDispatch();
  const value = useAppSelector((state) => state.interactionForm.sentiment);

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Observed/Inferred HCP Sentiment</label>
      <div className="mt-1 flex gap-4">
        {OPTIONS.map((opt) => (
          <label key={opt.value} className="flex cursor-pointer items-center gap-1.5 text-sm">
            <input
              type="radio"
              name="sentiment"
              checked={value === opt.value}
              onChange={() => dispatch(setSentiment(opt.value))}
            />
            <span className={`h-2 w-2 rounded-full ${opt.dotClass}`} />
            {opt.label}
          </label>
        ))}
      </div>
    </div>
  );
}
