import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setInteractionType } from "../../features/interactionForm/interactionFormSlice";
import type { InteractionType } from "../../types";

const OPTIONS: { value: InteractionType; label: string }[] = [
  { value: "meeting", label: "Meeting" },
  { value: "call", label: "Call" },
  { value: "email", label: "Email" },
  { value: "conference", label: "Conference" },
  { value: "virtual", label: "Virtual" },
];

export default function InteractionTypeSelect() {
  const dispatch = useAppDispatch();
  const value = useAppSelector((state) => state.interactionForm.interactionType);

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Interaction Type</label>
      <select
        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        value={value}
        onChange={(e) => dispatch(setInteractionType(e.target.value as InteractionType))}
      >
        {OPTIONS.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}
