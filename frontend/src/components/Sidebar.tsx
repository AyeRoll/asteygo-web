import { Compass, LayoutDashboard, Map, Settings2, Sparkles } from "lucide-react";

export type Page = "dashboard" | "trips" | "preferences" | "optimizer";

export function Sidebar({ page, onNavigate }: { page: Page; onNavigate: (page: Page) => void }) {
  const links: { id: Page; label: string; icon: typeof LayoutDashboard }[] = [
    { id: "dashboard", label: "Overview", icon: LayoutDashboard },
    { id: "trips", label: "Your trips", icon: Map },
    { id: "preferences", label: "Group preferences", icon: Settings2 },
    { id: "optimizer", label: "Optimize a trip", icon: Sparkles },
  ];
  return <aside className="sidebar">
    <button aria-label="Go to overview" className="brand" onClick={() => onNavigate("dashboard")}><span className="brand-mark"><Compass size={21} strokeWidth={2.2} /></span><span>asteygo<span className="brand-period">.</span></span></button>
    <div className="side-label">YOUR SPACE</div>
    <nav className="nav-links" aria-label="Main navigation">
      {links.map(({ id, label, icon: Icon }) => <button aria-current={page === id ? "page" : undefined} className={`nav-link ${page === id ? "active" : ""}`} key={id} onClick={() => onNavigate(id)}><Icon size={18} strokeWidth={1.8} /><span>{label}</span>{id === "trips" && <span className="nav-count" />}</button>)}
    </nav>
    <div className="sidebar-bottom"><div className="sidebar-note"><span className="note-star">✳</span><p>Good trips start with <strong>good company.</strong></p><span className="note-scribble">made for your people ↗</span></div><div className="profile-chip"><span className="profile-avatar">Y</span><span><strong>Your space</strong><small>Personal planner</small></span><span className="profile-dots">···</span></div></div>
  </aside>;
}
