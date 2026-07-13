import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setDate, setTime } from "../../features/interactionForm/interactionFormSlice";

export default function DateTimeFields() {
  const dispatch = useAppDispatch();
  const { date, time } = useAppSelector((state) => state.interactionForm);

  return (
    <div className="grid grid-cols-2 gap-3">
      <div>
        <label className="block text-xs font-medium text-slate-500">Date</label>
        <input
          type="date"
          className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
          value={date}
          onChange={(e) => dispatch(setDate(e.target.value))}
        />
      </div>
      <div>
        <label className="block text-xs font-medium text-slate-500">Time</label>
        <input
          type="time"
          className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
          value={time}
          onChange={(e) => dispatch(setTime(e.target.value))}
        />
      </div>
    </div>
  );
}
