import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { deleteAgent, listAgents, setAgentActive } from "../api/agents";
import type { Agent } from "../types/agents";

function preview(text: string, n = 70) {
  return text.length > n ? text.slice(0, n).trimEnd() + "…" : text;
}

export default function Dashboard() {
  const queryClient = useQueryClient();
  const {
    data: agents = [],
    isLoading,
    error,
  } = useQuery({ queryKey: ["agents"], queryFn: listAgents });

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ["agents"] });

  const toggle = useMutation({
    mutationFn: (a: Agent) => setAgentActive(a.id, !a.active),
    onSuccess: (a) => {
      toast.success(`${a.name} ${a.active ? "activated" : "deactivated"}`);
      invalidate();
    },
    onError: (e: Error) => toast.error(e.message),
  });

  const remove = useMutation({
    mutationFn: (a: Agent) => deleteAgent(a.id),
    onSuccess: (a) => {
      toast.success(`Deleted ${a.name}`);
      invalidate();
    },
    onError: (e: Error) => toast.error(e.message),
  });

  if (isLoading) return <p className="text-neutral-400">Loading…</p>;
  if (error)
    return <p className="text-red-500">Failed to load reviewers: {(error as Error).message}</p>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Reviewers</h2>
        <Link
          to="/new"
          className="rounded-lg bg-indigo-600 px-3 py-1.5 text-sm font-medium hover:bg-indigo-500"
        >
          + New Reviewer
        </Link>
      </div>

      {agents.length === 0 ? (
        <p className="text-neutral-400">No reviewers yet — create your first one.</p>
      ) : (
        <table className="w-full table-fixed text-sm text-left">
          <thead className="border-b border-neutral-700 text-neutral-400">
            <tr>
              <th className="w-1/6 py-2">Name</th>
              <th className="w-1/6 py-2">Provider / Model</th>
              <th className="w-1/3 py-2">Generation Prompt</th>
              <th className="w-24 py-2">Status</th>
              <th className="w-40 py-2 text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {agents.map((a) => (
              <tr key={a.id} className="border-b border-neutral-800 align-top hover:bg-neutral-800/40">
                <td className="py-3 font-medium">{a.name}</td>
                <td className="py-3">
                  <span className="text-neutral-300">{a.provider}</span>
                  <br />
                  <span className="text-xs text-neutral-500">{a.model || "(default)"}</span>
                </td>
                <td className="py-3 pr-4 text-neutral-300">{preview(a.generation_prompt)}</td>
                <td className="py-3">
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs ${
                      a.active ? "bg-green-900/60 text-green-300" : "bg-neutral-700 text-neutral-300"
                    }`}
                  >
                    {a.active ? "active" : "inactive"}
                  </span>
                </td>
                <td className="py-3">
                  <div className="flex justify-end gap-2 text-xs">
                    <Link to={`/edit/${a.id}`} className="text-indigo-400 hover:underline">
                      Edit
                    </Link>
                    <button
                      onClick={() => toggle.mutate(a)}
                      className="text-neutral-300 hover:underline"
                    >
                      {a.active ? "Deactivate" : "Activate"}
                    </button>
                    <button
                      onClick={() => {
                        if (confirm(`Delete "${a.name}"?`)) remove.mutate(a);
                      }}
                      className="text-red-400 hover:underline"
                    >
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
