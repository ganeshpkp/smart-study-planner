import EmailNotificationSettings from "../components/EmailNotificationSettings";
import { useEffect, useState } from "react";
import {
  Settings as SettingsIcon,
  User, Bell, Save, RotateCcw,
  Calendar, Clock
} from "lucide-react";

import {
  studentApi, asList
} from "../api/student";

import { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

const days = [
  "monday", "tuesday", "wednesday",
  "thursday", "friday", "saturday", "sunday"
];

const defaultPreferences = {
  daily_availability: Object.fromEntries(
    days.map(day => [day, 0])
  ),
  session_minutes: 60,
  break_minutes: 10,
  revision_minutes: 30,
  preferred_study_time: "flexible",
  learning_style: "mixed",
  adaptive_scheduling: true,
  exam_reminders: true,
  daily_reminders: true,
  reminder_days: [1, 3, 7],
  theme: "system",
};

function normalizePreferences(data) {
  const source = data.preferences || data;

  return {
    ...Object.fromEntries(
      Object.entries(defaultPreferences).map(
        ([key, value]) => [key, source[key] ?? value]
      )
    ),
    daily_availability: {
      ...defaultPreferences.daily_availability,
      ...(source.daily_availability || {}),
    },
  };
}

export default function Settings() {
  const { student, user, refreshStudent } = useAuth();

  const id = student._id;

  const [profile, setProfile] = useState({
    full_name: student.full_name || "",
    college: student.college || "",
    course: student.course || "",
    branch: student.branch || "",
    semester: student.semester || 1,
    academic_year: student.academic_year || "",
    weekly_available_hours:
      student.weekly_available_hours ?? 0,
  });

  const [preferences, setPreferences] =
    useState(defaultPreferences);

  const [reminders, setReminders] = useState([]);
  const [reminderDays, setReminderDays] = useState("1, 3, 7");

  const [busy, setBusy] = useState(false);
  const [preferencesLoaded, setPreferencesLoaded] = useState(false);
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

  async function loadReminders() {
    const data = await studentApi.reminders(id);

    setReminders(asList(data, "reminders"));
  }

  async function loadPreferences() {
    const data = await studentApi.preferences(id);
    const next = normalizePreferences(data);

    setPreferences(next);
    setReminderDays(next.reminder_days.join(", "));
    setPreferencesLoaded(true);
  }

  useEffect(() => {
    run(async () => {
      const results = await Promise.allSettled([
        loadPreferences(),
        loadReminders(),
      ]);

      const failed = results.find(
        result => result.status === "rejected"
      );

      if (failed) throw failed.reason;
    });
  }, [id]);

  function updateProfileField(key, value) {
    setProfile(old => ({
      ...old,
      [key]: value,
    }));
  }

  function updatePreference(key, value) {
    setPreferences(old => ({
      ...old,
      [key]: value,
    }));
  }

  function updateAvailability(day, value) {
    setPreferences(old => ({
      ...old,
      daily_availability: {
        ...old.daily_availability,
        [day]: Number(value),
      },
    }));
  }

  function saveProfile(e) {
    e.preventDefault();

    run(async () => {
      await studentApi.updateProfile(id, {
        ...profile,
        semester: Number(profile.semester),
        weekly_available_hours:
          Number(profile.weekly_available_hours),
        academic_year:
          profile.academic_year.trim() || null,
        subjects: student.subjects || [],
      });

      await refreshStudent();
      setSuccess("Student profile updated.");
    });
  }

  function savePreferences(e) {
    e.preventDefault();

    run(async () => {
      const values = Object.values(
        preferences.daily_availability
      );

      if (values.some(
        value => !Number.isFinite(value) ||
          value < 0 || value > 24
      )) {
        throw new Error(
          "Daily availability must be between 0 and 24 hours."
        );
      }

      const tokens = reminderDays
        .split(",")
        .map(value => value.trim())
        .filter(Boolean);

      if (tokens.some(value => !/^\d+$/.test(value))) {
        throw new Error(
          "Enter reminder days as comma-separated whole numbers."
        );
      }

      const parsedDays = [...new Set(tokens.map(Number))];

      if (parsedDays.length > 30) {
        throw new Error("Maximum 30 reminder day values.");
      }

      if (
        Number(preferences.revision_minutes) >
        Number(preferences.session_minutes)
      ) {
        throw new Error(
          "Revision duration cannot exceed session duration."
        );
      }

      await studentApi.updatePreferences(id, {
        ...preferences,
        session_minutes: Number(preferences.session_minutes),
        break_minutes: Number(preferences.break_minutes),
        revision_minutes: Number(preferences.revision_minutes),
        reminder_days: parsedDays,
      });

      await loadPreferences();
      await loadReminders();

      setSuccess("Study preferences saved.");
    });
  }

  function resetPreferences() {
    if (!window.confirm("Restore default study preferences?")) {
      return;
    }

    run(async () => {
      await studentApi.resetPreferences(id);
      await loadPreferences();
      await loadReminders();

      setSuccess("Default preferences restored.");
    });
  }

  const weeklyHours = Object.values(
    preferences.daily_availability
  ).reduce((sum, value) => sum + Number(value), 0);

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Settings</h1>
          <p>Manage your profile and personalize your study plan.</p>
        </div>

        <SettingsIcon size={32} color="#6366f1" />
      </div>

      {error && <div className="error-box">{error}</div>}
      {success && <div className="success-box">{success}</div>}

      <section className="panel workspace-section">
        <div className="button-group">
          <User size={23} color="#6366f1" />
          <h3>Student profile</h3>
        </div>

        <form onSubmit={saveProfile}>
          <div className="form-grid">
            {[
              ["full_name", "Full name", 150],
              ["college", "College / University", 200],
              ["course", "Course", 100],
              ["branch", "Branch", 100],
              ["academic_year", "Academic year", 100],
            ].map(([key, label, max]) => (
              <div key={key}>
                <label>{label}</label>

                <input
                  value={profile[key]}
                  maxLength={max}
                  required={key !== "academic_year"}
                  onChange={e =>
                    updateProfileField(key, e.target.value)
                  }
                />
              </div>
            ))}

            <div>
              <label>Semester</label>

              <input
                type="number"
                min="1"
                max="20"
                value={profile.semester}
                onChange={e =>
                  updateProfileField("semester", e.target.value)
                }
                required
              />
            </div>

            <div>
              <label>Weekly available hours</label>

              <input
                type="number"
                min="0"
                max="168"
                step="0.5"
                value={profile.weekly_available_hours}
                onChange={e =>
                  updateProfileField(
                    "weekly_available_hours", e.target.value
                  )
                }
                required
              />
            </div>

            <div>
              <label>Account email</label>

              <input
                value={user?.email || ""}
                readOnly
              />
            </div>
          </div>

          <button className="btn primary" disabled={busy}>
            <Save size={18} /> Save profile
          </button>
        </form>
      </section>

      <form onSubmit={savePreferences}>
        <fieldset
          disabled={busy || !preferencesLoaded}
          className="settings-fieldset"
        >
          <section className="panel workspace-section">
            <div className="section-row">
              <div className="button-group">
                <Calendar size={22} color="#6366f1" />
                <h3>Daily study availability</h3>
              </div>

              <span className="pill">
                {weeklyHours.toFixed(1)} hrs / week
              </span>
            </div>

            <p className="muted">
              Enter the number of hours you can study each day.
            </p>

            <div className="availability-grid">
              {days.map(day => (
                <div className="availability-card" key={day}>
                  <label>
                    {day.charAt(0).toUpperCase() + day.slice(1)}
                  </label>

                  <input
                    type="number"
                    min="0"
                    max="24"
                    step="0.25"
                    value={preferences.daily_availability[day]}
                    onChange={e =>
                      updateAvailability(day, e.target.value)
                    }
                    required
                  />

                  <small className="muted">Hours</small>
                </div>
              ))}
            </div>
          </section>

          <section className="panel workspace-section">
            <div className="button-group">
              <Clock size={22} color="#6366f1" />
              <h3>Study preferences</h3>
            </div>

            <div className="form-grid">
              {[
                ["session_minutes", "Session duration", 15, 180],
                ["break_minutes", "Break duration", 0, 60],
                ["revision_minutes", "Revision duration", 0, 180],
              ].map(([key, label, min, max]) => (
                <div key={key}>
                  <label>{label} (minutes)</label>

                  <input
                    type="number"
                    min={min}
                    max={max}
                    value={preferences[key]}
                    onChange={e =>
                      updatePreference(key, Number(e.target.value))
                    }
                    required
                  />
                </div>
              ))}

              <div>
                <label>Preferred study time</label>

                <select
                  value={preferences.preferred_study_time}
                  onChange={e =>
                    updatePreference(
                      "preferred_study_time", e.target.value
                    )
                  }
                >
                  <option value="morning">Morning</option>
                  <option value="afternoon">Afternoon</option>
                  <option value="evening">Evening</option>
                  <option value="night">Night</option>
                  <option value="flexible">Flexible</option>
                </select>
              </div>

              <div>
                <label>Learning preference</label>

                <select
                  value={preferences.learning_style}
                  onChange={e =>
                    updatePreference(
                      "learning_style", e.target.value
                    )
                  }
                >
                  <option value="visual">Visual</option>
                  <option value="reading">Reading</option>
                  <option value="practice">Practice</option>
                  <option value="mixed">Mixed</option>
                </select>
              </div>

              <div>
                <label>Theme preference</label>

                <select
                  value={preferences.theme}
                  onChange={e =>
                    updatePreference("theme", e.target.value)
                  }
                >
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                  <option value="system">System</option>
                </select>

                <small className="muted">
                  Saved preference; global theme integration pending.
                </small>
              </div>
            </div>

            <label className="settings-toggle">
              <div>
                <strong>Adaptive scheduling</strong>
                <p className="muted">
                  Save your preference for performance-based planning.
                </p>
              </div>

              <input
                type="checkbox"
                checked={preferences.adaptive_scheduling}
                onChange={e =>
                  updatePreference(
                    "adaptive_scheduling", e.target.checked
                  )
                }
              />
            </label>
          </section>

          <section className="panel workspace-section">
            <div className="button-group">
              <Bell size={22} color="#6366f1" />
              <h3>Reminder preferences</h3>
            </div>

            {[
              ["exam_reminders", "Exam reminders",
                "View reminders for upcoming examinations."],
              ["daily_reminders", "Daily study reminders",
                "View reminders about your study routine."],
            ].map(([key, title, description]) => (
              <label className="settings-toggle" key={key}>
                <div>
                  <strong>{title}</strong>
                  <p className="muted">{description}</p>
                </div>

                <input
                  type="checkbox"
                  checked={preferences[key]}
                  onChange={e =>
                    updatePreference(key, e.target.checked)
                  }
                />
              </label>
            ))}

            <label>Exam reminder days</label>

            <input
              value={reminderDays}
              onChange={e => setReminderDays(e.target.value)}
              placeholder="1, 3, 7"
            />

            <p className="muted">
              Enter days before an exam, separated by commas.
            </p>

            <div className="button-group">
              <button className="btn primary">
                <Save size={18} /> Save preferences
              </button>

              <button
                type="button"
                className="btn secondary"
                onClick={resetPreferences}
              >
                <RotateCcw size={17} /> Restore defaults
              </button>
            </div>
          </section>
        </fieldset>
      </form>

      <section className="panel workspace-section">
        <div className="section-row">
          <h3>My reminders</h3>

          <button
            className="btn secondary"
            disabled={busy}
            onClick={() => run(loadReminders)}
          >
            Refresh
          </button>
        </div>

        {!reminders.length && (
          <div className="empty-state">
            No reminders available right now.
          </div>
        )}

        {reminders.map((item, index) => (
          <div className="reminder-card" key={index}>
            <Bell size={21} color="#6366f1" />

            <div className="grow">
              <strong>
                {item.title || item.subject_name ||
                 item.type || "Study reminder"}
              </strong>

              <p>
                {typeof item === "string"
                  ? item
                  : item.message ||
                    item.description ||
                    JSON.stringify(item)}
              </p>

              {item.exam_date && (
                <small className="muted">
                  Exam: {item.exam_date}
                </small>
              )}
            </div>

            {item.priority && (
              <span className="pill">{item.priority}</span>
            )}
          </div>
        ))}

        
        <p className="disclaimer">
          These reminders are displayed inside the application.
          Manage email notifications separately below.
        </p>
      </section>

      <EmailNotificationSettings />

    </>
  );
}

