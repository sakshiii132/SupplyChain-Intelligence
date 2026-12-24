import { useState } from "react";
import { login, register, type AuthResponse, type UserRole } from "../services/auth";
import { getApiErrorMessage } from "../services/errors";
import {
  BrainCircuit,
  LockKeyhole,
  Mail,
  UserPlus,
  LogIn,
  Eye,
  EyeOff,
} from "lucide-react";

interface LoginProps {
  onLoginSuccess: (user: AuthResponse["user"]) => void;
}

export default function Login({ onLoginSuccess }: LoginProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [requestedRole, setRequestedRole] = useState<UserRole>("analyst");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  function switchMode(nextMode: "login" | "register") {
    setMode(nextMode);
    setError("");
    setSuccess("");
    setPassword("");
    setConfirmPassword("");
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setSuccess("");

    try {
      if (mode === "register") {
        if (password.length < 12) {
          setError("Password must contain at least 12 characters.");
          return;
        }

        if (password !== confirmPassword) {
          setError("Passwords do not match.");
          return;
        }

        await register(email, password, requestedRole);
        setSuccess(
          "Registration submitted successfully. Your account is pending administrator approval. You can sign in after it has been approved."
        );
        setPassword("");
        setConfirmPassword("");
      } else {
        const response = await login(email, password);
        onLoginSuccess(response.user);
      }
    } catch (error: unknown) {
      setError(
        getApiErrorMessage(
          error,
          mode === "register"
            ? "Registration failed. Please check your details and try again."
            : "Login failed. Please check your email and password.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#080d19] px-4 py-8 text-slate-100">
      <div className="w-full max-w-md rounded-2xl border border-white/[0.08] bg-[#0c1424] p-8 shadow-2xl">
        <div className="mb-7 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-cyan-400/10 text-cyan-400">
            <BrainCircuit size={30} />
          </div>
          <h1 className="text-xl font-bold tracking-wide text-white">
            SUPPLYCHAIN INTELLIGENCE
          </h1>
          <p className="mt-2 text-sm text-slate-400">
            {mode === "login"
              ? "Sign in to access your workspace"
              : "Create an account and request workspace access"}
          </p>
        </div>

        <div className="mb-6 grid grid-cols-2 rounded-lg border border-white/10 bg-[#080d19] p-1">
          <button
            type="button"
            onClick={() => switchMode("login")}
            className={`flex items-center justify-center gap-2 rounded-md py-2.5 text-sm font-medium transition ${
              mode === "login"
                ? "bg-cyan-400 text-slate-950"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <LogIn size={16} />
            Sign in
          </button>
          <button
            type="button"
            onClick={() => switchMode("register")}
            className={`flex items-center justify-center gap-2 rounded-md py-2.5 text-sm font-medium transition ${
              mode === "register"
                ? "bg-cyan-400 text-slate-950"
                : "text-slate-400 hover:text-white"
            }`}
          >
            <UserPlus size={16} />
            Register
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Email address
            </label>
            <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080d19] px-3">
              <Mail size={18} className="text-slate-500" />
              <input
                type="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                className="w-full bg-transparent py-3 text-sm text-white outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Password
            </label>
            <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080d19] px-3">
              <LockKeyhole size={18} className="text-slate-500" />
              <input type={showPassword ? "text" : "password"}
                required
                minLength={mode === "register" ? 12 : 1}
                maxLength={128}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder={
                  mode === "register"
                    ? "At least 12 characters"
                    : "Enter your password"
                }
                className="w-full bg-transparent py-3 text-sm text-white outline-none"
              />
              <button
                type="button"
                onClick={() => setShowPassword((visible) => !visible)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                className="text-slate-400 hover:text-cyan-400"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
                        </div>
          </div>

          {mode === "register" && (
            <>
              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Confirm password
                </label>
                <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080d19] px-3">
                  <LockKeyhole size={18} className="text-slate-500" />
                  <input type={showConfirmPassword ? "text" : "password"}
                    required
                    maxLength={128}
                    value={confirmPassword}
                    onChange={(event) => setConfirmPassword(event.target.value)}
                    placeholder="Re-enter your password"
                    className="w-full bg-transparent py-3 text-sm text-white outline-none"
                  />
                                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword((visible) => !visible)}
                    aria-label={showConfirmPassword ? "Hide confirm password" : "Show confirm password"}
                    className="text-slate-400 hover:text-cyan-400"
                  >
                    {showConfirmPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button></div>
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Requested account role
                </label>
                <select
                  value={requestedRole}
                  onChange={(event) =>
                    setRequestedRole(event.target.value as UserRole)
                  }
                  className="w-full rounded-lg border border-white/10 bg-[#080d19] px-3 py-3 text-sm text-white outline-none focus:border-cyan-400"
                >
                  <option value="analyst">Analyst</option>
                  <option value="admin">Administrator</option>
                </select>
                <p className="mt-2 text-xs text-slate-500">
                  All registrations require approval from the main administrator.
                  Requesting administrator access does not grant it automatically.
                </p>
              </div>
            </>
          )}

          {error && (
            <p role="alert" className="rounded-lg border border-rose-400/20 bg-rose-400/10 p-3 text-sm text-rose-300">
              {error}
            </p>
          )}

          {success && (
            <div role="status" className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 p-3 text-sm text-emerald-300">
              {success}
              <button
                type="button"
                onClick={() => switchMode("login")}
                className="mt-3 block font-semibold text-emerald-200 underline underline-offset-4"
              >
                Return to sign in
              </button>
            </div>
          )}

          {!success && (
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-cyan-400 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:opacity-50"
            >
              {loading
                ? mode === "login"
                  ? "Signing in..."
                  : "Submitting registration..."
                : mode === "login"
                  ? "Sign in"
                  : "Submit registration"}
            </button>
          )}
        </form>

        <p className="mt-6 text-center text-xs text-slate-500">
          Secure access · SupplyChain Intelligence
        </p>
      </div>
    </div>
  );
}
