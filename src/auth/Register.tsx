import { useState, type FormEvent } from "react";
import { useAuth, type UserRole } from "./AuthContext";
import "./Auth.css";

interface RegisterProps {
  onShowLogin: () => void;
}

export default function Register({ onShowLogin }: RegisterProps) {
  const { register } = useAuth();

  const [role, setRole] = useState<UserRole>("farmer");

  const [form, setForm] = useState({
    name: "",
    phone: "",
    password: "",
    state: "",
    district: "",
    village: "",
    skills: "",
    experience: "0",
    daily_wage: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  }

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await register({
        name: form.name.trim(),
        phone: form.phone.trim(),
        password: form.password,
        role,
        ...(role === "worker"
          ? {
              state: form.state.trim(),
              district: form.district.trim(),
              village: form.village.trim(),
              skills: form.skills.trim(),
              experience: Number(form.experience),
              daily_wage: Number(form.daily_wage),
            }
          : {}),
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Registration failed."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card register-card">

        <div className="auth-brand">
          <span className="auth-logo">🌱</span>
          <h1>Smart Agriculture AI</h1>
          <p>Join our agricultural community</p>
        </div>

        <div className="auth-heading">
          <h2>Create Account</h2>
          <p>Register to access Smart Agriculture AI.</p>
        </div>

        {/* ROLE SELECTION */}

        <div className="role-selector">
          <button
            type="button"
            className={role === "farmer" ? "role-active" : ""}
            onClick={() => setRole("farmer")}
          >
            👨‍🌾 Farmer
          </button>

          <button
            type="button"
            className={role === "worker" ? "role-active" : ""}
            onClick={() => setRole("worker")}
          >
            👷 Worker
          </button>
        </div>

        <form onSubmit={handleSubmit}>

          <label htmlFor="register-name">Full Name</label>
          <input
            id="register-name"
            name="name"
            value={form.name}
            onChange={handleChange}
            placeholder="Enter your full name"
            minLength={2}
            maxLength={100}
            required
          />

          <label htmlFor="register-phone">Phone Number</label>
          <input
            id="register-phone"
            name="phone"
            type="tel"
            value={form.phone}
            onChange={handleChange}
            placeholder="Enter your phone number"
            minLength={10}
            maxLength={15}
            required
          />

          <label htmlFor="register-password">Password</label>
          <input
            id="register-password"
            name="password"
            type="password"
            value={form.password}
            onChange={handleChange}
            placeholder="Create a password"
            minLength={8}
            required
          />

          {/* WORKER DETAILS */}

          {role === "worker" && (
            <div className="worker-register-fields">

              <div className="register-divider">
                Worker Information
              </div>

              <label htmlFor="register-state">State</label>
              <input
                id="register-state"
                name="state"
                value={form.state}
                onChange={handleChange}
                placeholder="Enter your state"
                required
              />

              <label htmlFor="register-district">District</label>
              <input
                id="register-district"
                name="district"
                value={form.district}
                onChange={handleChange}
                placeholder="Enter your district"
                required
              />

              <label htmlFor="register-village">Village</label>
              <input
                id="register-village"
                name="village"
                value={form.village}
                onChange={handleChange}
                placeholder="Enter your village"
                required
              />

              <label htmlFor="register-skills">Skills</label>
              <textarea
                id="register-skills"
                name="skills"
                value={form.skills}
                onChange={handleChange}
                placeholder="Example: Ploughing, harvesting, irrigation"
                required
              />

              <label htmlFor="register-experience">
                Experience (Years)
              </label>
              <input
                id="register-experience"
                name="experience"
                type="number"
                min="0"
                value={form.experience}
                onChange={handleChange}
                required
              />

              <label htmlFor="register-wage">
                Expected Daily Wage (₹)
              </label>
              <input
                id="register-wage"
                name="daily_wage"
                type="number"
                min="1"
                value={form.daily_wage}
                onChange={handleChange}
                placeholder="Example: 600"
                required
              />

            </div>
          )}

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
            {loading
              ? "Creating Account..."
              : `Register as ${role === "farmer" ? "Farmer" : "Worker"}`}
          </button>

        </form>

        <div className="auth-footer">
          Already have an account?{" "}
          <button type="button" onClick={onShowLogin}>
            Login
          </button>
        </div>

        <div className="auth-security">
          🔒 Secure registration powered by Smart Agriculture AI
        </div>

      </div>
    </div>
  );
}