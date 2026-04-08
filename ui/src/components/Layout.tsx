import { NavLink, Outlet } from "react-router-dom";

const navItems = [
  { to: "/", label: "Workflow Templates" },
  { to: "/runs/new", label: "New Run" },
  { to: "/history", label: "Run History" },
  { to: "/settings", label: "Settings" },
];

export function Layout() {
  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(240,108,78,0.16),_transparent_36%),linear-gradient(180deg,_#f4efe6_0%,_#eef4ef_100%)] text-ink">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <header className="mb-8 flex flex-col gap-5 rounded-panel border border-white/70 bg-white/80 p-6 shadow-panel backdrop-blur">
          <div className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
            <div>
              <p className="text-sm uppercase tracking-[0.3em] text-pine/70">Local-first AI platform</p>
              <h1 className="mt-2 text-4xl font-bold tracking-tight">Agent Orchestration Engine</h1>
              <p className="mt-3 max-w-3xl text-sm text-slate">
                Stateful multi-agent workflow execution with approvals, retries, memory, and trace visibility.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
              <Metric label="Agents" value="5 roles" />
              <Metric label="Runtime" value="FastAPI + Ollama" />
              <Metric label="State" value="SQLite" />
              <Metric label="Tracing" value="Step-by-step" />
            </div>
          </div>
          <nav className="flex flex-wrap gap-2">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-full px-4 py-2 text-sm font-medium transition ${
                    isActive ? "bg-ink text-white" : "bg-mist text-slate hover:bg-sand"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </header>
        <main>
          <Outlet />
        </main>
      </div>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-mist px-3 py-3">
      <div className="text-xs uppercase tracking-[0.2em] text-pine/70">{label}</div>
      <div className="mt-1 font-semibold">{value}</div>
    </div>
  );
}

