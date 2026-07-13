import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setOutcomes } from "../../features/interactionForm/interactionFormSlice";

export default function OutcomesField() {
  const dispatch = useAppDispatch();
  const outcomes = useAppSelector((state) => state.interactionForm.outcomes);

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Outcomes</label>
      <textarea
        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        rows={2}
        placeholder="Key outcomes or agreements..."
        value={outcomes}
        onChange={(e) => dispatch(setOutcomes(e.target.value))}
      />
    </div>
  );
}
