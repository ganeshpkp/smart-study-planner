
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { GraduationCap, ArrowRight } from "lucide-react";

import { useAuth } from "../context/AuthContext";
import { getError } from "../api/client";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");

    try {
      const student = await login(email, password);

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

        <h1>Welcome back</h1>
        <p>Sign in to your academic workspace.</p>

        {error && <div className="error-box">{error}</div>}

        <form onSubmit={handleSubmit}>
          <label>Email address</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            autoComplete="email"
            required
          />

          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
            autoComplete="current-password"
            required
          />

          <button
            className="btn primary full-width"
            disabled={busy}
          >
            {busy ? "Signing in..." : "Sign in"}
            <ArrowRight size={18} />
          </button>
        </form>

        <p className="auth-switch">
          New to StudyFlow?{" "}
          <Link to="/register">Create an account</Link>
        </p>
      </div>
    </div>
  );
}