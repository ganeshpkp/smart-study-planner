
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  BookOpen,
  Clock,
  CalendarDays,
  Target,
  Flame,
  AlertTriangle,
  Plus,
  ArrowRight,
  Bell,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";

import { useAuth } from "../context/AuthContext";
import api, { getError } from "../api/client";

const riskColors = {
  Low: "#22c55e",
  Medium: "#f59e0b",
  High: "#ef4444",
  Unknown: "#94a3b8",
};

function StatCard({ title, value, icon: Icon, color }) {
  return (
    <div className="panel stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={23} />
      </div>

      <p>{title}</p>
      <h2>{value}</h2>
    </div>
  );
}

export default function Dashboard() {
  const { student } = useAuth();

  const [analytics, setAnalytics] = useState(null);
  const [activity, setActivity] = useState(null);
  const [reminders, setReminders] = useState([]);
  const [errors, setErrors] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      setLoading(true);
      setErrors([]);

      const base = `/students/${student._id}`;

      const results = await Promise.allSettled([
        api.get(`${base}/analytics`),
        api.get(`${base}/study-sessions/activity`),
        api.get(`${base}/reminders`),
      ]);

      if (!active) return;

      if (results[0].status === "fulfilled") {
        setAnalytics(results[0].value.data);
      }

      if (results[1].status === "fulfilled") {
        setActivity(results[1].value.data);
      }

      if (results[2].status === "fulfilled") {
        setReminders(
          results[2].value.data.reminders || []
        );
      }

      setErrors(
        results
          .filter((result) => result.status === "rejected")
          .map((result) => getError(result.reason))
      );

      setLoading(false);
    }

    loadDashboard();

    return () => {
      active = false;
    };
  }, [student._id]);

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner" />
        Loading dashboard...
      </div>
    );
  }

  const overview = analytics?.overview || {};
  const study = activity?.overview || {};

  const subjects = analytics?.subject_analytics || [];
  const exams = analytics?.upcoming_exams || [];

  const risks = Object.entries(
    analytics?.risk_distribution || {}
  )
    .map(([name, value]) => ({ name, value }))
    .filter((item) => item.value > 0);

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>
            Welcome, {student.full_name.split(" ")[0]}!
          </h1>
          <p>Here is your academic progress overview.</p>
        </div>

        <Link className="btn primary" to="/subjects">
          <Plus size={18} /> Add subject
        </Link>
      </div>

      {errors.length > 0 && (
        <div className="error-box">
          Some dashboard data could not be loaded:
          {" "}{errors.join("; ")}
        </div>
      )}

      <div className="welcome-banner">
        <div>
          <span>YOUR ACADEMIC JOURNEY</span>
          <h2>Small steps. Big progress.</h2>
          <p>
            Stay consistent, track your goals and make
            every study session count.
          </p>

          <Link className="btn white" to="/timetable">
            Plan your studies <ArrowRight size={17} />
          </Link>
        </div>

        <Target size={120} className="banner-art" />
      </div>

      <div className="stats-grid">
        <StatCard
          title="Total subjects"
          value={overview.total_subjects ??
            student.subjects?.length ?? 0}
          icon={BookOpen}
          color="purple"
        />

        <StatCard
          title="Syllabus completed"
          value={
            overview.completion_percentage == null
              ? "—"
              : `${overview.completion_percentage}%`
          }
          icon={Target}
          color="green"
        />

        <StatCard
          title="Study hours this week"
          value={
            activity
              ? `${study.weekly_study_hours ?? 0}h`
              : "—"
          }
          icon={Clock}
          color="blue"
        />

        <StatCard
          title="Upcoming exams"
          value={overview.upcoming_exam_count ?? "—"}
          icon={CalendarDays}
          color="orange"
        />

        <StatCard
          title="Current streak"
          value={
            activity
              ? `${study.current_streak ?? 0} days`
              : "—"
          }
          icon={Flame}
          color="orange"
        />

        <StatCard
          title="High-risk subjects"
          value={overview.high_risk_subjects ?? "—"}
          icon={AlertTriangle}
          color="red"
        />
      </div>

      <div className="dashboard-grid">
        <section className="panel">
          <h3>Weekly study activity</h3>
          <p className="muted">Study hours over the last 7 days</p>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={activity?.weekly_activity || []}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e2e8f0"
                />
                <XAxis
                  dataKey="day"
                  tickFormatter={(day) => day.slice(0, 3)}
                  tickLine={false}
                />
                <YAxis tickLine={false} />
                <Tooltip />
                <Bar
                  dataKey="study_hours"
                  name="Study hours"
                  fill="#6366f1"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="panel">
          <h3>Academic risk distribution</h3>
          <p className="muted">Experimental ML predictions</p>

          {risks.length ? (
            <>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={risks}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={55}
                      outerRadius={85}
                      paddingAngle={3}
                    >
                      {risks.map((risk) => (
                        <Cell
                          key={risk.name}
                          fill={riskColors[risk.name]}
                        />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="chart-legend">
                {risks.map((risk) => (
                  <span key={risk.name}>
                    <i style={{
                      background: riskColors[risk.name]
                    }} />
                    {risk.name}: {risk.value}
                  </span>
                ))}
              </div>
            </>
          ) : (
            <div className="empty-state">
              Add subjects to see risk analysis.
            </div>
          )}
        </section>

        <section className="panel">
          <div className="section-row">
            <h3>Subject progress</h3>
            <Link to="/subjects">View all</Link>
          </div>

          {subjects.length === 0 && (
            <div className="empty-state">
              No subjects added yet.
            </div>
          )}

          {subjects.map((subject) => (
            <div
              className="subject-progress"
              key={subject.subject_id}
            >
              <div className="section-row">
                <strong>{subject.subject_name}</strong>
                <span>
                  {subject.completion_percentage ?? 0}%
                </span>
              </div>

              <div className="progress-track">
                <div
                  style={{
                    width: `${subject.completion_percentage ?? 0}%`,
                  }}
                />
              </div>

              <div className="section-row muted">
                <small>
                  {subject.completed_topics}/{subject.total_topics}
                  {" "}topics
                </small>

                <span
                  className="risk-tag"
                  style={{
                    color: riskColors[subject.risk_level],
                  }}
                >
                  {subject.risk_level} risk
                </span>
              </div>
            </div>
          ))}
        </section>

        <section className="panel">
          <h3>Upcoming examinations</h3>

          {exams.length === 0 && (
            <div className="empty-state">
              No upcoming examinations.
            </div>
          )}

          {exams.map((exam, index) => (
            <div className="list-row" key={index}>
              <div className="stat-icon purple">
                <CalendarDays size={20} />
              </div>

              <div className="grow">
                <strong>{exam.subject_name}</strong>
                <p className="muted">{exam.exam_date}</p>
              </div>

              <span className="pill">
                {exam.days_remaining} days
              </span>
            </div>
          ))}
        </section>

        <section className="panel">
          <h3><Bell size={19} /> Reminders</h3>

          {!reminders.length && (
            <div className="empty-state">
              No active reminders.
            </div>
          )}

          {reminders.map((reminder, index) => (
            <div className="list-row" key={index}>
              <div className="grow">
                <strong>{reminder.title}</strong>
                <p>{reminder.message}</p>
              </div>

              <span className="pill">
                {reminder.priority}
              </span>
            </div>
          ))}
        </section>

        <section className="panel">
          <h3>Study recommendations</h3>

          {!analytics?.recommendations?.length && (
            <div className="empty-state">
              Recommendations will appear as you add
              academic information.
            </div>
          )}

          {analytics?.recommendations?.map((item, index) => (
            <div className="list-row" key={index}>
              <div className="grow">
                <strong>{item.subject}</strong>
                <p>{item.message}</p>
              </div>
              <span className="pill">{item.priority}</span>
            </div>
          ))}
        </section>
      </div>

      <p className="disclaimer">
        Academic risk predictions are experimental and
        use a prototype model trained on synthetic data.
      </p>
    </>
  );
}