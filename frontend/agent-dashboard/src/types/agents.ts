export type Provider = "openai" | "anthropic";

export interface Agent {
  id: number;
  name: string;
  provider: Provider;
  model: string;
  generation_prompt: string;
  evaluation_prompt: string;
  active: boolean;
}

// Shape sent when creating/editing a reviewer.
export interface AgentInput {
  name: string;
  provider: Provider;
  model: string;
  generation_prompt: string;
  evaluation_prompt: string;
  active: boolean;
}
