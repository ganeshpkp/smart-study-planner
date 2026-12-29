
import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { GraduationCap, ArrowRight } from "lucide-react";

import { useAuth } from "../context/AuthContext";
import api, { getError } from "../api/client";

export default function Onboarding() {
  const { user, student, refreshStudent } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    college: "",
    course: "",
    branch: "",
    semester: "",
    academic_year: "",
    weekly_available_hours: "",
  });

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  if (student) {
    return <Navigate to="/dashboard" replace />;
  }

  function update(event) {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");

    try {
      await api.post("/students", {
        ...form,
        semester: Number(form.semester),
        weekly_available_hours: Number(
          form.weekly_available_hours
        ),
        academic_year: form.academic_year || null,
        subjects: [],
      });

      await refreshStudent();
      navigate("/dashboard");
    } catch (error) {
      setError(getError(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="panel onboarding-card">
        <div className="auth-logo">
          <GraduationCap size={32} />
        </div>

        <h1>Set up your academic profile</h1>
        <p>Tell us about your education and study availability.</p>

        {error && <div className="error-box">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            {[
              ["full_name", "Full name"],
              ["college", "College / University"],
              ["course", "Degree / Course"],
              ["branch", "Branch / Specialization"],
              ["academic_year", "Academic year"],
            ].map(([name, label]) => (
              <div key={name}>
                <label>{label}</label>
                <input
                  name={name}
                  value={form[name]}
                  onChange={update}
                  required={name !== "academic_year"}
                />
              </div>
            ))}

            <div>
              <label>Semester</label>
              <input
                name="semester"
                type="number"
                min="1"
                max="20"
                value={form.semester}
                onChange={update}
                required
              />
            </div>

            <div>
              <label>Available study hours per week</label>
              <input
                name="weekly_available_hours"
                type="number"
                min="0"
                max="168"
                step="0.5"
                value={form.weekly_available_hours}
                onChange={update}
                required
              />
            </div>
          </div>

          <button
            className="btn primary full-width"
            disabled={busy}
          >
            {busy ? "Saving profile..." : "Open dashboard"}
            <ArrowRight size={18} />
          </button>
        </form>
      </div>
    </div>
  );
}