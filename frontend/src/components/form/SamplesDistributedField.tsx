import { useState } from "react";

import { useAppDispatch, useAppSelector } from "../../app/hooks";
import { useSearchMaterialsQuery } from "../../features/materials/materialsApi";
import {
  addMaterialUsage,
  removeMaterialUsage,
  setMaterialQuantity,
} from "../../features/interactionForm/interactionFormSlice";

export default function SamplesDistributedField() {
  const dispatch = useAppDispatch();
  const materials = useAppSelector((state) => state.interactionForm.materials);
  const samples = materials.filter((m) => m.material.type === "sample");

  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const { data: results = [] } = useSearchMaterialsQuery({ search: query, type: "sample" }, { skip: !open });

  return (
    <div>
      <div className="flex items-center justify-between">
        <label className="block text-xs font-medium text-slate-500">Samples Distributed</label>
        <button
          type="button"
          className="text-xs font-medium text-slate-600 underline"
          onClick={() => setOpen((v) => !v)}
        >
          Add Sample
        </button>
      </div>

      {samples.length === 0 ? (
        <p className="mt-1 text-xs text-slate-400">No samples added</p>
      ) : (
        <ul className="mt-1 space-y-1">
          {samples.map((usage) => (
            <li
              key={usage.material.id}
              className="flex items-center justify-between rounded bg-slate-50 px-2 py-1 text-sm"
            >
              <span>{usage.material.name}</span>
              <span className="flex items-center gap-2">
                <input
                  type="number"
                  min={1}
                  className="w-14 rounded border border-slate-300 px-1 py-0.5 text-xs"
                  value={usage.quantity ?? ""}
                  placeholder="qty"
                  onChange={(e) =>
                    dispatch(
                      setMaterialQuantity({
                        materialId: usage.material.id,
                        quantity: e.target.value ? Number(e.target.value) : null,
                      }),
                    )
                  }
                />
                <button
                  type="button"
                  className="text-slate-400 hover:text-slate-700"
                  onClick={() => dispatch(removeMaterialUsage(usage.material.id))}
                >
                  ×
                </button>
              </span>
            </li>
          ))}
        </ul>
      )}

      {open && (
        <div className="mt-2 rounded-md border border-slate-200 bg-white p-2 shadow-sm">
          <input
            type="text"
            className="w-full rounded-md border border-slate-300 px-2 py-1 text-sm focus:border-slate-500 focus:outline-none"
            placeholder="Search samples..."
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
                    dispatch(addMaterialUsage({ material, quantity: 1 }));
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
