import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setFollowUpActions } from "../../features/interactionForm/interactionFormSlice";

export default function FollowUpActionsField() {
  const dispatch = useAppDispatch();
  const followUpActions = useAppSelector((state) => state.interactionForm.followUpActions);

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Follow-up Actions</label>
      <textarea
        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        rows={2}
        placeholder="Enter next steps or tasks..."
        value={followUpActions}
        onChange={(e) => dispatch(setFollowUpActions(e.target.value))}
      />
    </div>
  );
}
