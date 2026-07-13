import type { ToolCallResult } from "../../types";

const TOOL_LABELS: Record<string, string> = {
  log_interaction: "Logged interaction",
  edit_interaction: "Edited interaction",
  search_hcp_profile: "Looked up HCP profile",
  search_materials: "Searched materials",
  suggest_next_best_action: "Suggested next action",
  summarize_hcp_history: "Summarized history",
};

export default function ToolCallBadge({ toolCall }: { toolCall: ToolCallResult }) {
  const label = TOOL_LABELS[toolCall.tool_name] ?? toolCall.tool_name;
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600">
      <span className="h-1.5 w-1.5 rounded-full bg-slate-400" />
      {label}
    </span>
  );
}
