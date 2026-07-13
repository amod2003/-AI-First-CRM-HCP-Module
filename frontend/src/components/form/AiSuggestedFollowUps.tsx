import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { acceptSuggestedFollowUp } from "../../features/interactionForm/interactionFormSlice";

export default function AiSuggestedFollowUps() {
  const dispatch = useAppDispatch();
  const suggestions = useAppSelector((state) => state.interactionForm.aiSuggestedFollowUps);

  if (suggestions.length === 0) return null;

  return (
    <div>
      <p className="text-xs font-medium text-slate-500">AI Suggested Follow-ups:</p>
      <ul className="mt-1 space-y-1">
        {suggestions.map((suggestion) => (
          <li key={suggestion}>
            <button
              type="button"
              className="text-left text-xs text-slate-600 underline decoration-dotted hover:text-slate-900"
              onClick={() => dispatch(acceptSuggestedFollowUp(suggestion))}
              title="Click to add to Follow-up Actions"
            >
              + {suggestion}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
