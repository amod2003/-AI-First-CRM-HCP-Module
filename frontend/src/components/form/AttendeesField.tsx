import { useState, type KeyboardEvent } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { setAttendees } from "../../features/interactionForm/interactionFormSlice";

export default function AttendeesField() {
  const dispatch = useAppDispatch();
  const attendees = useAppSelector((state) => state.interactionForm.attendees);
  const [draft, setDraft] = useState("");

  function addAttendee() {
    const name = draft.trim();
    if (name && !attendees.includes(name)) {
      dispatch(setAttendees([...attendees, name]));
    }
    setDraft("");
  }

  function handleKeyDown(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addAttendee();
    }
  }

  return (
    <div>
      <label className="block text-xs font-medium text-slate-500">Attendees</label>
      <div className="mt-1 flex flex-wrap gap-1.5 rounded-md border border-slate-300 p-1.5">
        {attendees.map((name) => (
          <span
            key={name}
            className="flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-xs text-slate-700"
          >
            {name}
            <button
              type="button"
              className="text-slate-400 hover:text-slate-700"
              onClick={() => dispatch(setAttendees(attendees.filter((a) => a !== name)))}
            >
              ×
            </button>
          </span>
        ))}
        <input
          type="text"
          className="min-w-[8rem] flex-1 border-none px-1 py-0.5 text-sm focus:outline-none"
          placeholder="Enter names or search..."
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={addAttendee}
        />
      </div>
    </div>
  );
}
