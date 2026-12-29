
import { useEffect, useState } from "react";
import {
  BarChart3, RefreshCw, Camera,
  TrendingUp, AlertTriangle
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart, Bar,
  LineChart, Line,
  PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip,
  CartesianGrid, Legend
} from "recharts";

import {
  studentApi, localDate, asList
} from "../api/student";

import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

const colors = {
  Low: "#10b981",
  Medium: "#f59e0b",
  High: "#ef4444",
  Unknown: "#94a3b8",
};

export default function Analytics() {
  const { student } = useAuth();
  const id = student._id;

  const [analytics, setAnalytics] = useState({});
  const [history, setHistory] = useState({});
  const [activity, setActivity] = useState({});
  const [timetables, setTimetables] = useState([]);
  const [performance, setPerformance] = useState(null);

  const [selectedId, setSelectedId] = useState("");

  const [startDate, setStartDate] = useState(() => {
    const date = new Date();
    date.setDate(date.getDate() - 6);
    return localDate(date);
  });

  const [endDate, setEndDate] = useState(localDate());

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function run(action) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await action();
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy(false);
    }
  }

  async function loadDashboard() {
    const results = await Promise.allSettled([
      studentApi.analytics(id),
      studentApi.activity(id),
      studentApi.timetables(id),
      studentApi.progressHistory(id, startDate, endDate),
    ]);

    const setters = [
      setAnalytics,
      setActivity,
      data => setTimetables(asList(data, "timetables")),
      setHistory,
    ];

    results.forEach((result, index) => {
      if (result.status === "fulfilled") {
        setters[index](result.value);
      }
    });

    const failed = results.find(
      result => result.status === "rejected"
    );

    if (failed) {
      setError(getError(failed.reason));
    }
  }

  useEffect(() => {
    run(loadDashboard);
  }, [id]);

  function validateDates() {
    if (!startDate || !endDate) {
      throw new Error("Select both dates.");
    }

    if (startDate > endDate) {
      throw new Error("Start date must precede end date.");
    }

    if (endDate > localDate()) {
      throw new Error("End date cannot be in the future.");
    }
  }

  function loadHistory() {
    run(async () => {
      validateDates();

      const data = await studentApi.progressHistory(
        id, startDate, endDate
      );

      setHistory(data);
    });
  }

  function captureSnapshot() {
    run(async () => {
      await studentApi.snapshot(id);

      const data = await studentApi.progressHistory(
        id, startDate, endDate
      );

      setHistory(data);
      setSuccess("Today's progress snapshot saved.");
    });
  }

  function loadPerformance() {
    run(async () => {
      validateDates();

      if (!selectedId) {
        throw new Error("Select a saved timetable.");
      }

      const data = await studentApi.performance(
        id, selectedId, startDate, endDate
      );

      setPerformance(data);
    });
  }

  const overview = analytics.overview || {};

  const subjectAnalytics = asList(
    analytics, "subject_analytics", "subjects"
  );

  const progressRows = asList(
    history, "history", "progress_history", "snapshots"
  ).map(item => ({
    ...item,
    date: item.date || item.snapshot_date,
  }));

  const riskData = Object.entries(
    analytics.risk_distribution || {}
  ).map(([name, value]) => ({
    name,
    value: Number(value),
  })).filter(item => item.value > 0);

  const subjectChart = subjectAnalytics.map(item => ({
    name: item.subject_name,
    completion: item.completion_percentage ?? null,
  }));

  const performanceOverview = performance?.overview || {};

  const performanceRows = asList(
    performance, "daily_performance"
  ).map(item => ({
    ...item,
    planned: item.planned_hours ??
      (item.planned_minutes != null
        ? item.planned_minutes / 60 : null),
    actual: item.actual_hours ??
      (item.actual_minutes != null
        ? item.actual_minutes / 60 : null),
  }));

  const stats = [
    {
      label: "Syllabus completion",
      value: overview.completion_percentage != null
        ? `${overview.completion_percentage}%` : "—",
    },
    {
      label: "Completed topics",
      value: `${overview.completed_topics ?? 0} / ${
        overview.total_topics ?? 0
      }`,
    },
    {
      label: "Remaining study",
      value: `${overview.remaining_study_hours ?? 0} hrs`,
    },
    {
      label: "High-risk subjects",
      value: overview.high_risk_subjects ?? 0,
    },
  ];

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Academic Analytics</h1>
          <p>Understand your academic progress and study habits.</p>
        </div>

        <button
          className="btn secondary"
          disabled={busy}
          onClick={() => run(loadDashboard)}
        >
          <RefreshCw size={17} /> Refresh
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <div className="stats-grid">
        {stats.map(item => (
          <div className="panel stat-card" key={item.label}>
            <BarChart3 size={23} color="#6366f1" />
            <p className="muted">{item.label}</p>
            <h2>{item.value}</h2>
          </div>
        ))}
      </div>

      <div className="dashboard-grid">
        <section className="panel workspace-section">
          <h3>Subject-wise syllabus completion</h3>

          {!subjectChart.length ? (
            <div className="empty-state">No subject data yet.</div>
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={subjectChart}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Bar
                  dataKey="completion"
                  name="Completion %"
                  fill="#6366f1"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          )}
        </section>

        <section className="panel workspace-section">
          <h3>Academic risk distribution</h3>

          {!riskData.length ? (
            <div className="empty-state">
              No academic risk data available.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={riskData}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={65}
                  outerRadius={95}
                  label
                >
                  {riskData.map(item => (
                    <Cell
                      key={item.name}
                      fill={colors[item.name] || "#94a3b8"}
                    />
                  ))}
                </Pie>

                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}

          <p className="disclaimer">
            Academic risk is experimental and based on
            a model trained using synthetic data.
          </p>
        </section>
      </div>

      <section className="panel workspace-section">
        <h3>Detailed subject progress</h3>

        {subjectAnalytics.map((item, index) => (
          <div
            className="analytics-subject"
            key={item.subject_id || index}
          >
            <div className="section-row">
              <strong>{item.subject_name}</strong>

              <span
                className="pill"
                style={{
                  color: colors[item.risk_level] || "#64748b"
                }}
              >
                {item.risk_level || "Unknown"} risk
              </span>
            </div>

            <div className="section-row">
              <p className="muted">
                {item.completed_topics ?? 0} of
                {" "}{item.total_topics ?? 0} topics completed
              </p>

              <strong>
                {item.completion_percentage ?? "—"}%
              </strong>
            </div>

            <div className="progress-track">
              <div style={{
                width: `${Math.min(
                  100,
                  Math.max(0, item.completion_percentage || 0)
                )}%`
              }} />
            </div>

            <p className="muted">
              Remaining study: {item.remaining_study_hours ?? 0} hrs
              {" · "}
              Exam countdown: {item.days_to_exam ?? "Not set"}
            </p>
          </div>
        ))}
      </section>

      <section className="panel workspace-section">
        <div className="section-row">
          <h3>Historical progress</h3>

          <button
            className="btn secondary"
            disabled={busy}
            onClick={captureSnapshot}
          >
            <Camera size={17} /> Save snapshot
          </button>
        </div>

        <div className="form-grid">
          <div>
            <label>Start date</label>
            <input
              type="date"
              value={startDate}
              max={endDate}
              onChange={e => setStartDate(e.target.value)}
            />
          </div>

          <div>
            <label>End date</label>
            <input
              type="date"
              value={endDate}
              max={localDate()}
              onChange={e => setEndDate(e.target.value)}
            />
          </div>
        </div>

        <button
          className="btn primary"
          disabled={busy}
          onClick={loadHistory}
        >
          Load progress history
        </button>

        {progressRows.length ? (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={progressRows}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Legend />

              <Line
                type="monotone"
                dataKey="completion_percentage"
                name="Syllabus completion %"
                stroke="#6366f1"
                strokeWidth={3}
                dot={{ r: 5 }}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="empty-state">
            No progress snapshots for this date range.
          </div>
        )}

        <p className="muted">
          Historical progress builds over time.
          Save snapshots on different days to see trends.
        </p>
      </section>

      <section className="panel workspace-section">
        <h3>Planned vs actual performance</h3>

        <label>Select saved timetable</label>

        <select
          value={selectedId}
          onChange={e => {
            setSelectedId(e.target.value);
            setPerformance(null);
          }}
        >
          <option value="">Choose timetable</option>

          {timetables.map((item, index) => (
            <option
              key={item._id || item.timetable_id || index}
              value={item._id || item.timetable_id}
            >
              {item.plan?.start_date || item.start_date || "Plan"}
              {" to "}
              {item.plan?.end_date || item.end_date || ""}
              {" · "}
              {item.created_at
                ? new Date(item.created_at).toLocaleString()
                : `Timetable ${index + 1}`}
            </option>
          ))}
        </select>

        <button
          className="btn primary"
          disabled={busy || !selectedId}
          onClick={loadPerformance}
        >
          <TrendingUp size={18} /> Analyze performance
        </button>

        {performance && (
          <>
            <div className="stats-grid performance-stats">
              {[
                {
                  label: "Planned",
                  value: `${performanceOverview.planned_hours ?? "—"} hrs`
                },
                {
                  label: "Actual",
                  value: `${performanceOverview.actual_hours ?? "—"} hrs`
                },
                {
                  label: "Adherence",
                  value: performanceOverview.adherence_percentage != null
                    ? `${performanceOverview.adherence_percentage}%`
                    : "—"
                },
                {
                  label: "Backlog",
                  value: `${performanceOverview.backlog_hours ?? "—"} hrs`
                },
              ].map(item => (
                <div className="panel stat-card" key={item.label}>
                  <p className="muted">{item.label}</p>
                  <h2>{item.value}</h2>
                </div>
              ))}
            </div>

            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={performanceRows}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />

                <Bar
                  dataKey="planned"
                  name="Planned hours"
                  fill="#818cf8"
                />

                <Bar
                  dataKey="actual"
                  name="Actual hours"
                  fill="#10b981"
                />
              </BarChart>
            </ResponsiveContainer>

            <h3>Subject-wise performance</h3>

            {asList(performance, "subject_performance")
              .map((item, index) => (
                <div className="list-row" key={index}>
                  <strong className="grow">
                    {item.subject_name || item.subject}
                  </strong>

                  <span>
                    Planned: {item.planned_hours ?? "—"} hrs
                  </span>

                  <span>
                    Actual: {item.actual_hours ?? "—"} hrs
                  </span>
                </div>
              ))}

            <details>
              <summary>Complete performance report</summary>
              <pre className="api-result">
                {JSON.stringify(performance, null, 2)}
              </pre>
            </details>
          </>
        )}
      </section>

      <section className="panel workspace-section">
        <h3>Study consistency</h3>

        <div className="stats-grid">
          {[
            {
              label: "Total study hours",
              value: activity.overview?.total_study_hours ?? 0
            },
            {
              label: "Longest streak",
              value: `${activity.overview?.longest_streak ?? 0} days`
            },
            {
              label: "Study days",
              value: activity.overview?.total_study_days ?? 0
            },
          ].map(item => (
            <div className="panel stat-card" key={item.label}>
              <p className="muted">{item.label}</p>
              <h2>{item.value}</h2>
            </div>
          ))}
        </div>
      </section>

      <section className="panel workspace-section">
        <div className="button-group">
          <AlertTriangle size={22} color="#f59e0b" />
          <h3>Personalized recommendations</h3>
        </div>

        {asList(analytics, "recommendations").map(
          (item, index) => (
            <div className="recommendation-card" key={index}>
              <strong>
                {item.subject_name || item.title || "Recommendation"}
              </strong>

              <p>
                {typeof item === "string"
                  ? item
                  : item.message ||
                    item.recommendation ||
                    JSON.stringify(item)}
              </p>

              {item.priority && (
                <span className="pill">{item.priority}</span>
              )}
            </div>
          )
        )}

        {!asList(analytics, "recommendations").length && (
          <p className="muted">No recommendations available.</p>
        )}
      </section>
    </>
  );
}
