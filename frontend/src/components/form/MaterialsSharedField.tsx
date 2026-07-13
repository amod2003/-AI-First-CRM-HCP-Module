import { useState } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { useSearchMaterialsQuery } from "../../features/materials/materialsApi";
import { addMaterialUsage, removeMaterialUsage } from "../../features/interactionForm/interactionFormSlice";

export default function MaterialsSharedField() {
  const dispatch = useAppDispatch();
  const materials = useAppSelector((state) => state.interactionForm.materials);
  const shared = materials.filter((m) => m.material.type === "material");

  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const { data: results = [] } = useSearchMaterialsQuery(
    { search: query, type: "material" },
    { skip: !open },
  );

  return (
    <div>
      <div className="flex items-center justify-between">
        <label className="block text-xs font-medium text-slate-500">Materials Shared</label>
        <button
          type="button"
          className="text-xs font-medium text-slate-600 underline"
          onClick={() => setOpen((v) => !v)}
        >
          Search/Add
        </button>
      </div>

      {shared.length === 0 ? (
        <p className="mt-1 text-xs text-slate-400">No materials added</p>
      ) : (
        <ul className="mt-1 space-y-1">
          {shared.map((usage) => (
            <li
              key={usage.material.id}
              className="flex items-center justify-between rounded bg-slate-50 px-2 py-1 text-sm"
            >
              {usage.material.name}
              <button
                type="button"
                className="text-slate-400 hover:text-slate-700"
                onClick={() => dispatch(removeMaterialUsage(usage.material.id))}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}

      {open && (
        <div className="mt-2 rounded-md border border-slate-200 bg-white p-2 shadow-sm">
          <input
            type="text"
            className="w-full rounded-md border border-slate-300 px-2 py-1 text-sm focus:border-slate-500 focus:outline-none"
            placeholder="Search materials..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            autoFocus
          />
          <ul className="mt-1 max-h-40 overflow-y-auto">
            {results.map((material) => (
              <li key={material.id}>
                <button
                  type="button"
                  className="block w-full px-2 py-1.5 text-left text-sm hover:bg-slate-50"
                  onClick={() => {
                    dispatch(addMaterialUsage({ material, quantity: null }));
                    setOpen(false);
                    setQuery("");
                  }}
                >
                  {material.name}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
