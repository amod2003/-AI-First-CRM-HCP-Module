import { useState } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { useSearchHcpsQuery } from "../../features/hcps/hcpsApi";
import { setHcp } from "../../features/interactionForm/interactionFormSlice";

export default function HcpSelect() {
  const dispatch = useAppDispatch();
  const selectedHcp = useAppSelector((state) => state.interactionForm.hcp);
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);

  const { data: results = [], isFetching } = useSearchHcpsQuery(query || undefined, {
    skip: !open,
  });

  return (
    <div className="relative">
      <label className="block text-xs font-medium text-slate-500">HCP Name</label>
      <input
        type="text"
        className="mt-1 w-full rounded-md border border-slate-300 px-2 py-1.5 text-sm focus:border-slate-500 focus:outline-none"
        placeholder="Search or select HCP..."
        value={selectedHcp ? selectedHcp.name : query}
        onChange={(e) => {
          setQuery(e.target.value);
          dispatch(setHcp(null));
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 150)}
      />
      {open && (
        <div className="absolute z-10 mt-1 w-full rounded-md border border-slate-200 bg-white shadow-md">
          {isFetching && <p className="px-3 py-2 text-xs text-slate-400">Searching...</p>}
          {!isFetching && results.length === 0 && (
            <p className="px-3 py-2 text-xs text-slate-400">No matching HCPs.</p>
          )}
          {results.map((hcp) => (
            <button
              key={hcp.id}
              type="button"
              className="block w-full px-3 py-2 text-left text-sm hover:bg-slate-50"
              onMouseDown={() => {
                dispatch(setHcp(hcp));
                setQuery("");
                setOpen(false);
              }}
            >
              <span className="font-medium text-slate-900">{hcp.name}</span>
              <span className="ml-2 text-xs text-slate-500">
                {hcp.specialty} · {hcp.institution}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
