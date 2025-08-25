import { useEffect, useMemo, useState, type FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import { resetPassword } from "../../user/api/userApi";

const ResetPassword: React.FC = () => {
  const [search] = useSearchParams();
  const token = useMemo(() => search.get("token") ?? "", [search]);

  const [newPwd, setNewPwd] = useState("");
  const [confirmPwd, setConfirmPwd] = useState("");
  const [error, setError] = useState<string>("");
  const [status, setStatus] = useState<"idle" | "loading" | "success" | "error">("idle");

  const navigate = useNavigate();

  // If there is no token in URL, block the page
  useEffect(() => {
    if (!token) setError("Invalid or missing reset token.");
  }, [token]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");

    if (!token) {
      setError("Missing reset token.");
      return;
    }
    if (newPwd !== confirmPwd) {
      setError("Passwords do not match.");
      return;
    }
    if (newPwd.length < 8 || !/[A-Z]/.test(newPwd) || !/[0-9]/.test(newPwd)) {
      setError("Password must be at least 8 characters, include uppercase and number.");
      return;
    }

    try {
      setStatus("loading");
      await resetPassword({ token, newPassword: newPwd, confirmPassword: confirmPwd });
      setStatus("success");
      // small pause then go to login
      setTimeout(() => navigate("/login"), 1200);
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    } catch (err: any) {
      console.error("Reset password failed:", err);
      setStatus("error");
      setError(
        err?.response?.data?.detail ??
          "Unable to reset password. The link may have expired or is invalid."
      );
    }
  };

  return (
    <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded-lg shadow">
      <h2 className="text-2xl font-bold text-center mb-4">Reset Password</h2>

      {error && <p className="text-red-600 mb-4 text-sm">{error}</p>}
      {status === "success" && <p className="text-green-600 mb-4 text-sm">Password updated. Redirecting…</p>}

      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label className="block mb-1">New Password</label>
          <input
            type="password"
            value={newPwd}
            onChange={(e) => setNewPwd(e.target.value)}
            placeholder="Enter new password"
            className="w-full p-2 border rounded"
            autoComplete="new-password"
          />
        </div>

        <div className="mb-6">
          <label className="block mb-1">Confirm New Password</label>
          <input
            type="password"
            value={confirmPwd}
            onChange={(e) => setConfirmPwd(e.target.value)}
            placeholder="Confirm new password"
            className="w-full p-2 border rounded"
            autoComplete="new-password"
          />
        </div>

        <button
          type="submit"
          className="w-full bg-blue-600 text-white p-2 rounded hover:bg-blue-700 disabled:opacity-60"
          disabled={status === "loading" || !token}
        >
          {status === "loading" ? "Updating…" : "Update Password"}
        </button>
      </form>
    </div>
  );
};

export default ResetPassword;
