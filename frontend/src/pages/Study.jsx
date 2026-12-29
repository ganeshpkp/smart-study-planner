
import { useEffect, useState } from "react";
import {
  Timer, Play, Pause, RotateCcw,
  Clock, Flame, Trash2, Plus, BookOpen
} from "lucide-react";

import {
  ResponsiveContainer, BarChart, Bar,
  XAxis, YAxis, Tooltip, CartesianGrid
} from "recharts";

import {
  studentApi, localDate, asList
} from "../api/student";

import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Study() {
  const { student } = useAuth();

  const id = student._id;
  const subjects = student.subjects || [];

  const [sessions, setSessions] = useState([]);
  const [activity, setActivity] = useState({});

  const [subjectId, setSubjectId] = useState("");
  const [topicId, setTopicId] = useState("");
  const [studyDate, setStudyDate] = useState(localDate());
  const [duration, setDuration] = useState(60);
  const [sessionType, setSessionType] = useState("study");
  const [notes, setNotes] = useState("");

  const [elapsed, setElapsed] = useState(0);
  const [startedAt, setStartedAt] = useState(null);
  const [now, setNow] = useState(Date.now());

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const running = startedAt !== null;

  const seconds = elapsed + (
    running
      ? Math.max(0, Math.floor((now - startedAt) / 1000))
      : 0
  );

  const subject = subjects.find(
    item => item.subject_id === subjectId
  );

  const topics = (subject?.modules || [])
    .flatMap(module => module.topics || []);

  const overview = activity.overview || {};

  async function loadData() {
    const [sessionResponse, activityResponse] =
      await Promise.allSettled([
        studentApi.sessions(id),
        studentApi.activity(id),
      ]);

    if (sessionResponse.status === "fulfilled") {
      setSessions(
        asList(sessionResponse.value, "sessions")
      );
    } else {
      setError(getError(sessionResponse.reason));
    }

    if (activityResponse.status === "fulfilled") {
      setActivity(activityResponse.value);
    } else {
      setError(getError(activityResponse.reason));
    }
  }

  useEffect(() => {
    loadData();
  }, [id]);

  useEffect(() => {
    if (!running) return;

    const interval = setInterval(() => {
      setNow(Date.now());
    }, 250);

    return () => clearInterval(interval);
  }, [running]);

  function startTimer() {
    if (!subjectId) {
      setError("Select a subject before starting.");
      return;
    }

    setError("");
    const time = Date.now();

    setNow(time);
    setStartedAt(time);
  }

  function pauseTimer() {
    if (!running) return;

    setElapsed(old =>
      old + Math.floor((Date.now() - startedAt) / 1000)
    );

    setStartedAt(null);
  }

  function resetTimer() {
    setStartedAt(null);
    setElapsed(0);
  }

  function formatTimer(value) {
    return [
      Math.floor(value / 3600),
      Math.floor(value / 60) % 60,
      value % 60,
    ].map(item =>
      String(item).padStart(2, "0")
    ).join(":");
  }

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

  async function saveSession(minutes, date) {
    if (!subjectId) {
      throw new Error("Please select a subject.");
    }

    if (
      !Number.isInteger(minutes) ||
      minutes < 1 ||
      minutes > 1440
    ) {
      throw new Error("Duration must be 1–1440 minutes.");
    }

    await studentApi.logSession(id, {
      subject_id: subjectId,
      topic_id: topicId || null,
      study_date: date,
      duration_minutes: minutes,
      session_type: sessionType,
      notes: notes.trim() || null,
    });

    setNotes("");
    setSuccess("Study session saved successfully.");

    await loadData();
  }

  function logManual(e) {
    e.preventDefault();

    run(() =>
      saveSession(Number(duration), studyDate)
    );
  }

  function saveTimer() {
    const currentSeconds = elapsed + (
      running
        ? Math.floor((Date.now() - startedAt) / 1000)
        : 0
    );

    if (currentSeconds < 60) {
      setError("Study for at least one minute.");
      return;
    }

    pauseTimer();

    run(async () => {
      await saveSession(
        Math.floor(currentSeconds / 60),
        localDate()
      );

      resetTimer();
    });
  }

  function removeSession(sessionId) {
    if (!window.confirm("Delete this study session?")) {
      return;
    }

    run(async () => {
      await studentApi.deleteSession(id, sessionId);
      await loadData();

      setSuccess("Study session deleted.");
    });
  }

  const stats = [
    {
      label: "Today's study",
      value: `${overview.today_study_hours ?? 0} hrs`,
      Icon: Clock,
    },
    {
      label: "Weekly study",
      value: `${overview.weekly_study_hours ?? 0} hrs`,
      Icon: BookOpen,
    },
    {
      label: "Current streak",
      value: `${overview.current_streak ?? 0} days`,
      Icon: Flame,
    },
    {
      label: "Total sessions",
      value: overview.total_sessions ?? 0,
      Icon: Timer,
    },
  ];

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Study Tracker</h1>
          <p>Build consistent study habits and track your time.</p>
        </div>
        <Timer size={32} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <div className="stats-grid">
        {stats.map(({ label, value, Icon }) => (
          <div className="panel stat-card" key={label}>
            <Icon size={24} color="#6366f1" />
            <p className="muted">{label}</p>
            <h2>{value}</h2>
          </div>
        ))}
      </div>

      <div className="dashboard-grid">
        <section className="panel workspace-section">
          <h3>Study session details</h3>

          <form onSubmit={logManual}>
            <label>Subject</label>

            <select
              value={subjectId}
              disabled={busy || running || elapsed > 0}
              onChange={e => {
                setSubjectId(e.target.value);
                setTopicId("");
              }}
              required
            >
              <option value="">Select subject</option>

              {subjects.map(item => (
                <option
                  key={item.subject_id}
                  value={item.subject_id}
                >
                  {item.subject_name}
                </option>
              ))}
            </select>

            <label>Topic (optional)</label>

            <select
              value={topicId}
              disabled={busy || running || elapsed > 0}
              onChange={e => setTopicId(e.target.value)}
            >
              <option value="">General subject study</option>

              {topics.map(item => (
                <option
                  key={item.topic_id}
                  value={item.topic_id}
                >
                  {item.topic_name}
                </option>
              ))}
            </select>

            <label>Session type</label>

            <select
              value={sessionType}
              disabled={busy || running || elapsed > 0}
              onChange={e => setSessionType(e.target.value)}
            >
              <option value="study">Study</option>
              <option value="revision">Revision</option>
              <option value="practice">Practice</option>
              <option value="mock_test">Mock test</option>
            </select>

            <label>Study date</label>

            <input
              type="date"
              max={localDate()}
              value={studyDate}
              onChange={e => setStudyDate(e.target.value)}
              required
            />

            <label>Duration in minutes</label>

            <input
              type="number"
              min="1"
              max="1440"
              value={duration}
              onChange={e => setDuration(e.target.value)}
              required
            />

            <label>Session notes</label>

            <textarea
              rows={3}
              maxLength={2000}
              value={notes}
              onChange={e => setNotes(e.target.value)}
              placeholder="What did you study?"
            />

            <button
              className="btn primary full-width"
              disabled={busy || running || elapsed > 0}
            >
              <Plus size={18} /> Log study session
            </button>
          </form>
        </section>

        <section className="panel workspace-section">
          <h3>Focus timer</h3>

          <div className="focus-timer">
            <Timer size={42} color="#6366f1" />

            <p className="muted">
              {subject?.subject_name || "Select a subject"}
            </p>

            <div className="timer-display">
              {formatTimer(seconds)}
            </div>

            <span className="pill">
              {running ? "Studying" : "Paused / Ready"}
            </span>

            <div className="button-group timer-controls">
              {!running ? (
                <button
                  className="btn primary"
                  disabled={busy || !subjectId}
                  onClick={startTimer}
                >
                  <Play size={18} />
                  {elapsed ? "Resume" : "Start"}
                </button>
              ) : (
                <button
                  className="btn secondary"
                  onClick={pauseTimer}
                >
                  <Pause size={18} /> Pause
                </button>
              )}

              <button
                className="btn secondary"
                disabled={busy}
                onClick={() => {
                  if (
                    !seconds ||
                    window.confirm("Reset unsaved study time?")
                  ) {
                    resetTimer();
                  }
                }}
              >
                <RotateCcw size={18} /> Reset
              </button>
            </div>

            <button
              className="btn primary full-width"
              disabled={busy || seconds < 60}
              onClick={saveTimer}
            >
              Finish and save session
            </button>

            <p className="muted">
              Keep this page open while using the timer.
            </p>
          </div>
        </section>
      </div>

      <section className="panel workspace-section">
        <h3>Weekly study activity</h3>

        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={activity.weekly_activity || []}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="day" />
            <YAxis />
            <Tooltip />
            <Bar
              dataKey="study_hours"
              name="Study hours"
              fill="#6366f1"
              radius={[6, 6, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="panel workspace-section">
        <h3>Study session history</h3>

        {!sessions.length && (
          <div className="empty-state">
            No study sessions recorded yet.
          </div>
        )}

        {sessions.map((session, index) => (
          <div
            className="list-row"
            key={session._id || session.session_id || index}
          >
            <Clock size={22} color="#6366f1" />

            <div className="grow">
              <strong>{session.subject_name}</strong>

              <p className="muted">
                {session.topic_name || "General study"}
                {" · "}
                {session.study_date}
              </p>

              {session.notes && <p>{session.notes}</p>}
            </div>

            <span className="pill">
              {session.duration_minutes} min
            </span>

            <button
              className="icon-button"
              title="Delete session"
              disabled={busy}
              onClick={() =>
                removeSession(
                  session._id || session.session_id
                )
              }
            >
              <Trash2 size={18} />
            </button>
          </div>
        ))}
      </section>
    </>
  );
}
