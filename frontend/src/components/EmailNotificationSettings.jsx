
import { useEffect, useState } from "react";
import {
  Mail,
  ShieldCheck,
  Bell,
  History,
  CalendarDays,
  RefreshCw
} from "lucide-react";

import api, { getError } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function EmailNotificationSettings() {
  const { student } = useAuth();

  const studentId = student?._id;

  const [preferences, setPreferences] = useState(null);
  const [token, setToken] = useState("");
  const [verificationRequested, setVerificationRequested] =
    useState(false);

  const [history, setHistory] = useState([]);
  const [dailyPlan, setDailyPlan] = useState(null);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadPreferences() {
    const response = await api.get(
      "/notifications/preferences"
    );

    setPreferences(response.data.preferences);
  }

  async function loadHistory() {
    if (!studentId) return;

    const response = await api.get(
      `/notifications/${studentId}/history`
    );

    setHistory(response.data.notifications || []);
  }

  async function initialize() {
    setLoading(true);
    setError("");

    try {
      await Promise.all([
        loadPreferences(),
        loadHistory()
      ]);
    } catch (err) {
      setError(getError(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    initialize();
  }, [studentId]);

  async function performAction(action) {
    setBusy(true);
    setError("");
    setMessage("");

    try {
      await action();
    } catch (err) {
      setError(getError(err));
    } finally {
      setBusy(false);
    }
  }

  function requestVerification() {
    return performAction(async () => {
      const response = await api.post(
        "/notifications/verify/request"
      );

      setVerificationRequested(true);

      setMessage(
        response.data.message ||
        "Check your inbox for the verification token."
      );

      await loadPreferences();
    });
  }

  function confirmVerification(event) {
    event.preventDefault();

    return performAction(async () => {
      const response = await api.post(
        "/notifications/verify/confirm",
        { token: token.trim() }
      );

      setToken("");
      setVerificationRequested(false);

      setMessage(
        response.data.message ||
        "Email verified successfully."
      );

      await loadPreferences();
    });
  }

  function toggleNotifications() {
    return performAction(async () => {
      const response = await api.put(
        "/notifications/preferences",
        {
          email_notifications_enabled:
            !preferences.email_notifications_enabled
        }
      );

      setPreferences(response.data.preferences);
      setMessage("Email preferences updated.");
    });
  }

  function fetchDailyPlan() {
    return performAction(async () => {
      if (!studentId) return;

      const response = await api.get(
        `/notifications/${studentId}/daily-plan`
      );

      setDailyPlan(response.data);
    });
  }

  function refreshHistory() {
    return performAction(loadHistory);
  }

  function formatMinutes(minutes = 0) {
    const hours = Math.floor(minutes / 60);
    const remaining = minutes % 60;

    if (!hours) return `${remaining} min`;
    if (!remaining) return `${hours} hr`;

    return `${hours} hr ${remaining} min`;
  }

  if (loading) {
    return (
      <section className="panel">
        Loading email notification settings...
      </section>
    );
  }

  if (!preferences) {
    return (
      <section className="panel">
        <p className="error-box">
          {error || "Unable to load email preferences."}
        </p>

        <button
          className="btn secondary"
          onClick={initialize}
        >
          Retry
        </button>
      </section>
    );
  }

  return (
    <div className="email-notification-settings">

      <section className="panel">
        <div className="section-row">
          <h2>
            <Mail size={21} /> Email Notifications
          </h2>
        </div>

        <p className="muted">
          Receive personalized catch-up plans when you
          miss your daily study targets.
        </p>

        {error && (
          <div className="error-box">{error}</div>
        )}

        {message && (
          <div className="success-box">{message}</div>
        )}

        <div className="email-account-card">
          <div>
            <small className="muted">
              Registered email
            </small>

            <h4>{preferences.email}</h4>
          </div>

          <span
            className={
              preferences.email_verified
                ? "email-badge verified"
                : "email-badge unverified"
            }
          >
            {preferences.email_verified
              ? "Verified"
              : "Not verified"}
          </span>
        </div>

        {!preferences.email_verified && (
          <div className="email-verification-box">

            <button
              className="btn primary"
              disabled={busy}
              onClick={requestVerification}
            >
              <ShieldCheck size={17} />

              {verificationRequested
                ? "Resend verification email"
                : "Verify email address"}
            </button>

            <form
              className="email-verification-form"
              onSubmit={confirmVerification}
            >
              <label>Verification token</label>

              <input
                type="text"
                value={token}
                onChange={(e) =>
                  setToken(e.target.value)
                }
                placeholder="Paste the token from your email"
                autoComplete="off"
                required
              />

              <button
                className="btn primary"
                disabled={busy || token.trim().length < 20}
                type="submit"
              >
                Confirm verification
              </button>
            </form>

          </div>
        )}

        <div className="email-toggle-row">
          <div>
            <h4>
              <Bell size={18} /> Daily study reminders
            </h4>

            <p className="muted">
              Receive an email when yesterday's study
              targets were missed. Scheduled for 7 AM IST
              once automated delivery is deployed.
            </p>
          </div>

          <button
            type="button"
            role="switch"
            aria-label="Daily study reminders"
            aria-checked={
              preferences.email_notifications_enabled
            }
            disabled={
              busy || !preferences.email_verified
            }
            className={
              preferences.email_notifications_enabled
                ? "email-switch active"
                : "email-switch"
            }
            onClick={toggleNotifications}
          >
            <span />
          </button>
        </div>

        {!preferences.email_verified && (
          <p className="muted">
            Verify your email before enabling reminders.
          </p>
        )}
      </section>

      <section className="panel">
        <div className="section-row">
          <h2>
            <CalendarDays size={21} />
            Today's Catch-up Plan
          </h2>

          <button
            className="btn secondary"
            onClick={fetchDailyPlan}
            disabled={busy || !studentId}
          >
            <RefreshCw size={16} />
            Load plan
          </button>
        </div>

        {!dailyPlan && (
          <p className="muted">
            Load your personalized study plan to see
            missed targets and recommended topics.
          </p>
        )}

        {dailyPlan && (
          <>
            <p className="muted">
              {dailyPlan.date}
            </p>

            <div className="email-stat-grid">

              <div className="email-stat">
                <small>Yesterday's target</small>
                <strong>
                  {formatMinutes(
                    dailyPlan.yesterday_overview
                      ?.planned_minutes
                  )}
                </strong>
              </div>

              <div className="email-stat">
                <small>Yesterday's deficit</small>
                <strong>
                  {formatMinutes(
                    dailyPlan.yesterday_overview
                      ?.deficit_minutes
                  )}
                </strong>
              </div>

              <div className="email-stat">
                <small>Today's study plan</small>
                <strong>
                  {formatMinutes(
                    dailyPlan.overview?.scheduled_minutes
                  )}
                </strong>
              </div>

              <div className="email-stat">
                <small>Catch-up time</small>
                <strong>
                  {formatMinutes(
                    dailyPlan.overview?.catch_up_minutes
                  )}
                </strong>
              </div>

            </div>

            {!dailyPlan.missed_target && (
              <div className="success-box">
                No missed study targets detected
                for yesterday.
              </div>
            )}

            {(dailyPlan.daily_plan || []).map(
              (topic, index) => (
                <div
                  className="email-topic-row"
                  key={`${topic.topic_id}-${index}`}
                >
                  <div>
                    <strong>{topic.topic_name}</strong>

                    <p className="muted">
                      {topic.subject_name} · {topic.module_name}
                    </p>

                    <span className="email-badge">
                      {topic.session_type}
                    </span>

                    {topic.is_backlog && (
                      <span className="email-badge unverified">
                        Catch-up
                      </span>
                    )}
                  </div>

                  <strong>
                    {formatMinutes(topic.duration_minutes)}
                  </strong>
                </div>
              )
            )}

            {dailyPlan.deferred_topics?.length > 0 && (
              <div className="email-deferred">
                <h4>Deferred topics</h4>

                <p className="muted">
                  These topics could not fit into today's
                  available study time.
                </p>

                {dailyPlan.deferred_topics.map(
                  (topic, index) => (
                    <p key={index}>
                      {topic.subject_name} — {topic.topic_name}
                    </p>
                  )
                )}
              </div>
            )}
          </>
        )}
      </section>

      <section className="panel">
        <div className="section-row">
          <h2>
            <History size={21} />
            Notification History
          </h2>

          <button
            className="btn secondary"
            onClick={refreshHistory}
            disabled={busy}
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {history.length === 0 && (
          <p className="muted">
            No email notifications recorded yet.
          </p>
        )}

        {history.map((item) => (
          <div
            className="email-topic-row"
            key={item._id}
          >
            <div>
              <strong>
                {item.subject || "Daily study reminder"}
              </strong>

              <p className="muted">
                {item.notification_date}
              </p>
            </div>

            <span
              className={
                item.status === "accepted"
                  ? "email-badge verified"
                  : "email-badge unverified"
              }
            >
              {item.status === "accepted"
                ? "Accepted by email provider"
                : item.status}
            </span>
          </div>
        ))}
      </section>

    </div>
  );
}
