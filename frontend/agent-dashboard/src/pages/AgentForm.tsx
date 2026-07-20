import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import toast from "react-hot-toast";
import { createAgent, getAgent, updateAgent } from "../api/agents";
import type { AgentInput, Provider } from "../types/agents";

type Props = { mode: "create" | "edit" };

const MODEL_PLACEHOLDER: Record<Provider, string> = {
  openai: "gpt-4o-mini (leave blank for default)",
  anthropic: "claude-opus-4-8 (leave blank for default)",
};

const EMPTY: AgentInput = {
  name: "",
  provider: "openai",
  model: "",
  generation_prompt: "You are a rigorous code reviewer. Review the PR diff and leave concise, actionable feedback.",
  evaluation_prompt: "",
  active: true,
};

export default function AgentForm({ mode }: Props) {
  const { id } = useParams();
  const agentId = id ? Number(id) : undefined;
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [form, setForm] = useState<AgentInput>(EMPTY);

  const existing = useQuery({
    queryKey: ["agents", agentId],
    queryFn: () => getAgent(agentId!),
    enabled: mode === "edit" && agentId !== undefined,
  });

  useEffect(() => {
    if (existing.data) {
      const { name, provider, model, generation_prompt, evaluation_prompt, active } = existing.data;
      setForm({ name, provider, model, generation_prompt, evaluation_prompt, active });
    }
  }, [existing.data]);

  const save = useMutation({
    mutationFn: (data: AgentInput) =>
      mode === "create" ? createAgent(data) : updateAgent(agentId!, data),
    onSuccess: (a) => {
      toast.success(`${mode === "create" ? "Created" : "Saved"} ${a.name}`);
      queryClient.invalidateQueries({ queryKey: ["agents"] });
      navigate("/");
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const update = <K extends keyof AgentInput>(key: K, value: AgentInput[K]) =>
    setForm((f) => ({ ...f, [key]: value }));

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.name.trim()) return toast.error("Name is required");
    if (!form.generation_prompt.trim()) return toast.error("Generation prompt is required");
    save.mutate(form);
  };

  if (mode === "edit" && existing.isLoading)
    return <p className="text-neutral-400">Loading…</p>;

  return (
    <div className="max-w-2xl space-y-6">
      <h2 className="text-xl font-semibold">
        {mode === "create" ? "New Reviewer" : "Edit Reviewer"}
      </h2>

      <form onSubmit={onSubmit} className="space-y-5">
        <Field label="Name">
          <input
            className={inputClass}
            value={form.name}
            onChange={(e) => update("name", e.target.value)}
            placeholder="Security Reviewer"
            maxLength={100}
          />
        </Field>

        <div className="grid grid-cols-2 gap-4">
          <Field label="Provider">
            <select
              className={inputClass}
              value={form.provider}
              onChange={(e) => update("provider", e.target.value as Provider)}
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic (Claude)</option>
            </select>
          </Field>
          <Field label="Model">
            <input
              className={inputClass}
              value={form.model}
              onChange={(e) => update("model", e.target.value)}
              placeholder={MODEL_PLACEHOLDER[form.provider]}
              maxLength={100}
            />
          </Field>
        </div>

        <Field label="Generation prompt" hint="How this reviewer should review — its persona and focus.">
          <textarea
            className={`${inputClass} h-32 resize-y`}
            value={form.generation_prompt}
            onChange={(e) => update("generation_prompt", e.target.value)}
          />
        </Field>

        <Field label="Evaluation criteria" hint="Optional. Specific rules/standards to check against.">
          <textarea
            className={`${inputClass} h-24 resize-y`}
            value={form.evaluation_prompt}
            onChange={(e) => update("evaluation_prompt", e.target.value)}
            placeholder="e.g. OWASP Top 10, no hardcoded secrets, input validation on all endpoints"
          />
        </Field>

        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={form.active}
            onChange={(e) => update("active", e.target.checked)}
          />
          Active (runs automatically on new PRs)
        </label>

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={save.isPending}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium hover:bg-indigo-500 disabled:opacity-50"
          >
            {save.isPending ? "Saving…" : mode === "create" ? "Create" : "Save changes"}
          </button>
          <button
            type="button"
            onClick={() => navigate("/")}
            className="rounded-lg border border-neutral-700 px-4 py-2 text-sm hover:bg-neutral-800"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

const inputClass =
  "w-full rounded-lg border border-neutral-700 bg-neutral-900 px-3 py-2 text-sm outline-none focus:border-indigo-500";

function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="space-y-1">
      <label className="block text-sm font-medium">{label}</label>
      {hint && <p className="text-xs text-neutral-500">{hint}</p>}
      {children}
    </div>
  );
}
