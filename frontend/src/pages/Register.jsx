
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GraduationCap, ArrowRight } from "lucide-react";

import { useAuth } from "../context/AuthContext";
import { getError } from "../api/client";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
  });

  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function update(event) {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    if (form.password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    setBusy(true);

    try {
      const student = await register(form);
      navigate(student ? "/dashboard" : "/onboarding");
    } catch (error) {
      setError(getError(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card panel">
        <Link to="/" className="auth-logo">
          <GraduationCap size={32} />
        </Link>

        <h1>Create your account</h1>
        <p>Start your personalized academic journey.</p>

        {error && <div className="error-box">{error}</div>}

        <form onSubmit={handleSubmit}>
          <label>Full name</label>
          <input
            name="full_name"
            value={form.full_name}
            onChange={update}
            required
          />

          <label>Email address</label>
          <input
            name="email"
            type="email"
            value={form.email}
            onChange={update}
            required
          />

          <label>Password</label>
          <input
            name="password"
            type="password"
            minLength={12}
            maxLength={128}
            value={form.password}
            onChange={update}
            placeholder="At least 12 characters"
            autoComplete="new-password"
            required
          />

          <label>Confirm password</label>
          <input
            type="password"
            value={confirmPassword}
            onChange={(e) =>
              setConfirmPassword(e.target.value)
            }
            required
          />

          <button
            className="btn primary full-width"
            disabled={busy}
          >
            {busy ? "Creating account..." : "Create account"}
            <ArrowRight size={18} />
          </button>
        </form>

        <p className="auth-switch">
          Already registered?{" "}
          <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}