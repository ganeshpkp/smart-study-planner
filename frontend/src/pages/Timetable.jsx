
import { useEffect, useState } from "react";

import {
  CalendarDays, Clock, Sparkles,
  RefreshCw, Trash2, Download,
  AlertTriangle, BookOpen
} from "lucide-react";

import api, { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

const weekdays = [
  "monday", "tuesday", "wednesday",
  "thursday", "friday", "saturday", "sunday"
];

function localDate(offset = 0) {
  const date = new Date();
  date.setDate(date.getDate() + offset);

  return [
    date.getFullYear(),
    String(date.getMonth() + 1).padStart(2, "0"),
    String(date.getDate()).padStart(2, "0")
  ].join("-");
}

export default function Timetable() {
  const { student } = useAuth();

  const base = `/students/${student._id}/timetables`;

  const [availability, setAvailability] = useState(
    Object.fromEntries(weekdays.map(day => [day, 0]))
  );

  const [startDate, setStartDate] = useState(localDate());
  const [endDate, setEndDate] = useState(localDate(6));
  const [sessionMinutes, setSessionMinutes] = useState(60);
  const [revisionMinutes, setRevisionMinutes] = useState(30);

  const [saved, setSaved] = useState([]);
  const [plan, setPlan] = useState(null);
  const [selectedId, setSelectedId] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const weeklyHours = Object.values(availability)
    .reduce((sum, value) => sum + Number(value), 0);

  async function loadSaved() {
    const response = await api.get(base);
    setSaved(response.data.timetables || []);
  }

  useEffect(() => {
    loadSaved().catch(e => setError(getError(e)));
  }, [base]);

  async function run(action, message) {
    setBusy(true);
    setError("");
    setSuccess("");

    try {
      await action();
      if (message) setSuccess(message);
    } catch (e) {
      setError(getError(e));
    } finally {
      setBusy(false);
    }
  }

  function getPayload() {
    return {
      daily_availability: Object.fromEntries(
        weekdays.map(day => [
          day, Number(availability[day])
        ])
      ),
      start_date: startDate,
      end_date: endDate,
      session_minutes: Number(sessionMinutes),
      revision_minutes: Number(revisionMinutes),
    };
  }

  function validate() {
    if (weeklyHours <= 0) {
      throw new Error("Enter your daily study availability.");
    }

    if (endDate < startDate) {
      throw new Error("End date must be after or equal to start date.");
    }

    if (startDate < localDate()) {
      throw new Error("Choose today or a future start date.");
    }

    if (Number(revisionMinutes) > Number(sessionMinutes)) {
      throw new Error(
        "Revision duration cannot exceed session duration."
      );
    }

    if (Number(sessionMinutes) < 1 ||
        Number(sessionMinutes) > 180) {
      throw new Error("Session duration must be 1–180 minutes.");
    }

    if (Number(revisionMinutes) < 0) {
      throw new Error("Revision duration cannot be negative.");
    }

    if (Object.values(availability).some(
      h => !Number.isFinite(Number(h)) ||
           Number(h) < 0 || Number(h) > 24
    )) {
      throw new Error("Daily availability must be 0–24 hours.");
    }
  }

  async function createPlan() {
    validate();

    const response = await api.post(
      `${base}/generate`, getPayload()
    );

    const data = response.data;

    const record = data.timetable ||
      data.saved_timetable ||
      data;

    const generatedPlan = record.plan ||
      data.plan ||
      (Array.isArray(record.timetable) ? record : null);

    await loadSaved();

    if (!generatedPlan ||
        !Array.isArray(generatedPlan.timetable)) {
      throw new Error(
        "Plan saved. Select it from Saved Timetables to view it."
      );
    }

    setPlan(generatedPlan);

    setSelectedId(
      record._id ||
      record.timetable_id ||
      data.timetable_id ||
      ""
    );
  }

  function generate(e) {
    e.preventDefault();

    run(createPlan, "Smart timetable generated successfully.");
  }

  
function regenerate() {
  if (!window.confirm(
    "Adapt your timetable using recent study performance and current syllabus progress?"
  )) return;

  run(async () => {
    validate();

    const response = await api.post(
      `/students/${student._id}/adaptive/generate`,
      {
        ...getPayload(),
        previous_timetable_id: selectedId || null,
        adapt_to_performance: true,
        include_today: false,
        lookback_days: 7,
      }
    );

    const data = response.data;

    const record =
      data.saved_timetable ||
      data.timetable ||
      data.adaptive_timetable ||
      data;

    const generatedPlan =
      record.plan ||
      data.plan ||
      (Array.isArray(record.timetable) ? record : null);

    await loadSaved();

    if (
      !generatedPlan ||
      !Array.isArray(generatedPlan.timetable)
    ) {
      throw new Error(
        "Unexpected adaptive timetable response. Check Saved Timetables."
      );
    }

    setPlan(generatedPlan);

    setSelectedId(
      record._id ||
      record.timetable_id ||
      data.timetable_id ||
      ""
    );

  }, "Adaptive timetable generated successfully.");
}


  function openSaved(id) {
    run(async () => {
      const response = await api.get(`${base}/${id}`);

      const record = response.data.timetable ||
        response.data;

      const result = record.plan || record;

      if (!Array.isArray(result.timetable)) {
        throw new Error("Unexpected timetable response format.");
      }

      setPlan(result);
      setSelectedId(id);
    });
  }

  function removeSaved(id) {
    if (!window.confirm("Delete this saved timetable?")) return;

    run(async () => {
      await api.delete(`${base}/${id}`);

      if (selectedId === id) {
        setPlan(null);
        setSelectedId("");
      }

      await loadSaved();
    }, "Timetable deleted.");
  }

  function downloadCSV() {
    if (!plan) return;

    const rows = [[
      "Date", "Day", "Subject", "Module",
      "Topic", "Session Type", "Duration Minutes"
    ]];

    for (const day of plan.timetable || []) {
      for (const session of day.sessions || []) {
        rows.push([
          day.date,
          day.day,
          session.subject_name,
          session.module_name,
          session.topic_name,
          session.session_type,
          session.duration_minutes
        ]);
      }
    }

    const csv = rows.map(row =>
      row.map(value => {
        let text = String(value ?? "");

        if (/^[=+\-@\t\r]/.test(text)) {
          text = "'" + text;
        }

        return `"${text.replace(/"/g, '""')}"`;
      }).join(",")
    ).join("\n");

    const blob = new Blob([csv], {
      type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "study-timetable.csv";
    link.click();

    URL.revokeObjectURL(url);
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Smart Timetable</h1>
          <p>
            Personalized schedules based on your syllabus,
            exam deadlines and academic progress.
          </p>
        </div>

        <CalendarDays size={30} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <section className="panel workspace-section">
        <h3>Configure your study plan</h3>

        <form onSubmit={generate}>
          <div className="form-grid">
            <div>
              <label>Start date</label>
              <input
                type="date"
                min={localDate()}
                value={startDate}
                onChange={e => setStartDate(e.target.value)}
                required
              />
            </div>

            <div>
              <label>End date</label>
              <input
                type="date"
                min={startDate}
                value={endDate}
                onChange={e => setEndDate(e.target.value)}
                required
              />
            </div>

            <div>
              <label>Study session duration (minutes)</label>
              <input
                type="number"
                min="1"
                max="180"
                value={sessionMinutes}
                onChange={e => setSessionMinutes(e.target.value)}
                required
              />
            </div>

            <div>
              <label>Revision duration (minutes)</label>
              <input
                type="number"
                min="0"
                max="180"
                value={revisionMinutes}
                onChange={e => setRevisionMinutes(e.target.value)}
                required
              />
            </div>
          </div>

          <h3 style={{ marginTop: 25 }}>
            Daily study availability
          </h3>

          <div className="availability-grid">
            {weekdays.map(day => (
              <div className="availability-card" key={day}>
                <label>{day.slice(0, 3).toUpperCase()}</label>

                <input
                  type="number"
                  min="0"
                  max="24"
                  step="0.5"
                  value={availability[day]}
                  onChange={e => setAvailability(old => ({
                    ...old,
                    [day]: e.target.value
                  }))}
                  required
                />

                <small className="muted">hours</small>
              </div>
            ))}
          </div>

          <div className="section-row">
            <p>
              Weekly availability: <strong>{weeklyHours} hours</strong>
            </p>
          </div>

          <button
            className="btn primary"
            disabled={busy}
          >
            <Sparkles size={18} />
            {busy ? "Generating..." : "Generate smart timetable"}
          </button>
        </form>
      </section>

      <section className="panel workspace-section">
        <h3>Saved timetables</h3>

        {!saved.length && (
          <div className="empty-state">
            No timetables generated yet.
          </div>
        )}

        {saved.map(item => {
          const id = item._id || item.timetable_id;

          return (
            <div className="list-row" key={id}>
              <div className="stat-icon purple">
                <CalendarDays size={20} />
              </div>

              <div className="grow">
                <strong>
                  {item.plan?.start_date || item.start_date || "Study plan"}
                  {" — "}
                  {item.plan?.end_date || item.end_date || ""}
                </strong>

                <p>
                  {item.plan?.total_scheduled_hours ?? ""}
                  {" scheduled hours"}
                </p>
              </div>

              <button
                className="btn secondary"
                disabled={busy}
                onClick={() => openSaved(id)}
              >
                View
              </button>

              <button
                className="icon-button"
                disabled={busy}
                onClick={() => removeSaved(id)}
                title="Delete timetable"
              >
                <Trash2 size={18} />
              </button>
            </div>
          );
        })}
      </section>

      {plan && (
        <>
          <div className="page-heading">
            <div>
              <h2>Your personalized study schedule</h2>
              <p>{plan.start_date} to {plan.end_date}</p>
            </div>

            <div className="button-group">
              <button
                className="btn secondary"
                onClick={downloadCSV}
              >
                <Download size={17} /> Export CSV
              </button>

              <button
                className="btn primary"
                onClick={regenerate}
                disabled={busy}
              >
                <RefreshCw size={17} /> Regenerate
              </button>
            </div>
          </div>

          <div className="stats-grid">
            {[
              ["Scheduled hours", plan.total_scheduled_hours ?? 0],
              ["Study sessions", plan.total_sessions ?? 0],
              ["Unscheduled topics", plan.unscheduled_topics?.length || 0]
            ].map(([label, value]) => (
              <div className="panel stat-card" key={label}>
                <div className="stat-icon purple">
                  <Clock size={20} />
                </div>
                <p>{label}</p>
                <h2>{value}</h2>
              </div>
            ))}
          </div>

          {!!plan.subject_analysis?.length && (
            <section className="panel workspace-section">
              <h3>Academic risk analysis</h3>

              {plan.subject_analysis.map((subject, i) => (
                <div className="list-row" key={i}>
                  <div className="stat-icon purple">
                    <BookOpen size={20} />
                  </div>

                  <div className="grow">
                    <strong>{subject.subject_name}</strong>
                    <p>
                      {subject.days_to_exam} days to exam
                      {" · "}
                      {subject.remaining_study_hours}h remaining
                    </p>
                  </div>

                  <span className={`pill risk-${
                    subject.risk_level?.toLowerCase()
                  }`}>
                    {subject.risk_level} risk
                  </span>
                </div>
              ))}

              <p className="disclaimer">
                Experimental ML predictions trained on synthetic data.
              </p>
            </section>
          )}

          <div className="timetable-grid">
            {plan.timetable?.map((day, i) => (
              <section className="panel day-card" key={i}>
                <div className="section-row">
                  <div>
                    <h3>{day.day}</h3>
                    <p className="muted">{day.date}</p>
                  </div>

                  <span className="pill">
                    {Math.round(
                      (day.scheduled_minutes || 0) / 60 * 100
                    ) / 100}h
                  </span>
                </div>

                <div className="progress-track">
                  <div style={{
                    width: `${
                      day.available_hours > 0
                        ? Math.min(
                            100,
                            day.scheduled_minutes /
                            (day.available_hours * 60) * 100
                          )
                        : 0
                    }%`
                  }} />
                </div>

                {!day.sessions?.length && (
                  <div className="empty-state">
                    No sessions scheduled.
                  </div>
                )}

                {day.sessions?.map((session, j) => (
                  <div
                    key={j}
                    className={`session-card ${
                      session.session_type === "revision"
                        ? "revision-session" : ""
                    }`}
                  >
                    <div className="section-row">
                      <span className="pill">
                        {session.session_type}
                      </span>

                      <small>
                        {session.duration_minutes} min
                      </small>
                    </div>

                    <h3>{session.subject_name}</h3>
                    <p>{session.topic_name}</p>

                    <small className="muted">
                      {session.module_name}
                    </small>
                  </div>
                ))}
              </section>
            ))}
          </div>

          {!!plan.unscheduled_topics?.length && (
            <section className="panel workspace-section">
              <div className="button-group">
                <AlertTriangle color="#f59e0b" />
                <h3>Remaining unscheduled workload</h3>
              </div>

              <p className="muted">
                Increase your availability or extend the
                planning period where exam deadlines permit.
              </p>

              {plan.unscheduled_topics.map((topic, i) => (
                <div className="list-row" key={i}>
                  <div className="grow">
                    <strong>{topic.topic_name}</strong>
                    <p>{topic.subject_name}</p>
                  </div>

                  <span className="pill">
                    {(topic.remaining_study_minutes || 0) +
                     (topic.remaining_revision_minutes || 0)} min
                  </span>
                </div>
              ))}
            </section>
          )}
        </>
      )}
    </>
  );
}
