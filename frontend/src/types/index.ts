export type HcpTier = "A" | "B" | "C";

export interface Hcp {
  id: string;
  name: string;
  specialty: string;
  institution: string;
  tier: HcpTier;
  email?: string | null;
  phone?: string | null;
}

export type MaterialType = "material" | "sample";

export interface Material {
  id: string;
  name: string;
  type: MaterialType;
  category?: string | null;
  description?: string | null;
}

export interface InteractionMaterialUsage {
  material: Material;
  quantity?: number | null;
}

export type InteractionType = "meeting" | "call" | "email" | "conference" | "virtual";
export type Sentiment = "positive" | "neutral" | "negative";
export type InteractionSource = "form" | "chat";

export interface Interaction {
  id: string;
  hcp: Hcp;
  rep_id: string;
  interaction_type: InteractionType;
  date: string;
  time?: string | null;
  attendees: string[];
  topics_discussed?: string | null;
  materials: InteractionMaterialUsage[];
  sentiment: Sentiment;
  outcomes?: string | null;
  follow_up_actions?: string | null;
  ai_suggested_follow_ups: string[];
  source: InteractionSource;
  raw_chat_text?: string | null;
}

export interface MaterialUsageInput {
  material_id: string;
  quantity?: number | null;
}

export interface InteractionCreateInput {
  hcp_id: string;
  rep_id: string;
  interaction_type: InteractionType;
  date: string;
  time?: string | null;
  attendees: string[];
  topics_discussed?: string | null;
  materials: MaterialUsageInput[];
  sentiment: Sentiment;
  outcomes?: string | null;
  follow_up_actions?: string | null;
  ai_suggested_follow_ups?: string[];
  source?: InteractionSource;
  raw_chat_text?: string | null;
}

export interface ToolCallResult {
  tool_name: string;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
}

export interface ChatResponse {
  reply: string;
  tool_calls: ToolCallResult[];
  interaction: Interaction | null;
}

export interface ChatMessageUI {
  id: string;
  role: "user" | "assistant";
  content: string;
  toolCalls?: ToolCallResult[];
}
