
import { useState } from "react";

import {
  NavLink,
  Outlet,
  useNavigate,
} from "react-router-dom";

import {
  GraduationCap,
  LayoutDashboard,
  BookOpen,
  CalendarDays,
  Timer,
  ChartNoAxesCombined,
  Bot,
  NotebookPen,
  ClipboardCheck,
  Settings,
  LogOut,
  Menu,
  X,
  Bell,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

const navigation = [
  ["/dashboard", "Dashboard", LayoutDashboard],
  ["/subjects", "My Subjects", BookOpen],
  ["/timetable", "Smart Timetable", CalendarDays],
  ["/study", "Study Tracker", Timer],
  ["/analytics", "Analytics", ChartNoAxesCombined],
  ["/assistant", "AI Assistant", Bot],
  ["/notes", "AI Notes", NotebookPen],
  ["/quizzes", "AI Quizzes", ClipboardCheck],
  ["/settings", "Settings", Settings],
];

export default function Layout() {
  const { user, student, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <div className="app-layout">
      {open && (
        <div
          className="sidebar-overlay"
          onClick={() => setOpen(false)}
        />
      )}

      <aside className={`sidebar ${open ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap size={26} />
          </div>

          <div>
            <strong>StudyFlow AI</strong>
            <small>Smart Study Planner</small>
          </div>

          <button
            className="mobile-close icon-button"
            onClick={() => setOpen(false)}
          >
            <X />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map(([path, label, Icon]) => (
            <NavLink
              key={path}
              to={path}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `nav-item ${isActive ? "active" : ""}`
              }
            >
              <Icon size={19} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="profile-mini">
            <div className="avatar">
              {(student?.full_name ||
                user?.full_name ||
                "S")[0].toUpperCase()}
            </div>

            <div>
              <strong>
                {student?.full_name || user?.full_name}
              </strong>
              <small>Student account</small>
            </div>
          </div>

          <button
            className="nav-item logout"
            onClick={handleLogout}
          >
            <LogOut size={19} />
            Sign out
          </button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <button
            className="icon-button mobile-menu"
            onClick={() => setOpen(true)}
          >
            <Menu />
          </button>

          <div>
            <strong>Student Workspace</strong>
            <small>
              {student?.college} · Semester {student?.semester}
            </small>
          </div>

          <div className="topbar-actions">
            <button
              className="icon-button"
              title="Reminders"
              onClick={() => navigate("/dashboard")}
            >
              <Bell size={21} />
            </button>

            <div className="avatar">
              {(student?.full_name || "S")[0].toUpperCase()}
            </div>
          </div>
        </header>

        <div className="page-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}