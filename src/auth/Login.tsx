import { useState, type FormEvent } from "react";
import { useAuth } from "./AuthContext";
import "./Auth.css";

interface LoginProps {
  onShowRegister: () => void;
}

export default function Login({ onShowRegister }: LoginProps) {
  const { login } = useAuth();

  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    setError("");
    setLoading(true);

    try {
      await login(phone, password);
      // AuthContext updates the authenticated user.
      // App.tsx will display the correct dashboard.
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">

        <div className="auth-brand">
          <span className="auth-logo">🌱</span>
          <h1>Smart Agriculture AI</h1>
          <p>Intelligent solutions for modern agriculture</p>
        </div>

        <div className="auth-heading">
          <h2>Welcome Back!</h2>
          <p>Login to continue to your dashboard.</p>
        </div>

        <form onSubmit={handleSubmit}>

          <label htmlFor="login-phone">Phone Number</label>

          <input
            id="login-phone"
            type="tel"
            placeholder="Enter your registered phone number"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            required
          />

          <label htmlFor="login-password">Password</label>

          <input
            id="login-password"
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {error && (
            <div className="auth-error">
              {error}
            </div>
          )}

          <button
            type="submit"
            className="auth-submit"
            disabled={loading}
          >
            {loading ? "Signing in..." : "Login"}
          </button>

        </form>

        <div className="auth-footer">
          Don't have an account?{" "}
          <button onClick={onShowRegister}>
            Create Account
          </button>
        </div>

        <div className="auth-security">
          🔒 Secure authentication for Farmers and Workers
        </div>

      </div>
    </div>
  );
}