import { BrowserRouter as Router, Routes, Route, NavLink } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import AgentForm from "./pages/AgentForm";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `block rounded-lg px-3 py-2 hover:bg-neutral-800 ${
    isActive ? "bg-neutral-800 font-medium" : ""
  }`;

export default function App() {
  return (
    <Router>
      <div className="flex h-screen w-full bg-neutral-950 text-neutral-50">
        {/* Sidebar */}
        <aside className="w-60 shrink-0 border-r border-neutral-800 p-4">
          <h1 className="mb-1 text-xl font-bold">Code Reviewers</h1>
          <p className="mb-6 text-xs text-neutral-500">Custom AI PR reviewers</p>
          <nav className="space-y-2 text-sm">
            <NavLink className={linkClass} to="/" end>
              Dashboard
            </NavLink>
            <NavLink className={linkClass} to="/new">
              + New Reviewer
            </NavLink>
          </nav>
        </aside>

        {/* Main area */}
        <main className="flex-1 overflow-y-auto p-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/new" element={<AgentForm mode="create" />} />
            <Route path="/edit/:id" element={<AgentForm mode="edit" />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}
