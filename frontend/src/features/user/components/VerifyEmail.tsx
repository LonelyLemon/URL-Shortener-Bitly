import React, { useEffect, useRef, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";

import { verifyEmail, resendVerification } from "../api/userApi";

const VerifyEmail: React.FC = () => {
    const [params] = useSearchParams();
    const [msg, setMsg] = useState("Verifying...");
    const [error, setError] = useState(false);
    const navigate = useNavigate();
    
    const didRun = useRef(false);

    useEffect(() => {
        if (didRun.current) return;
        didRun.current = true;

        const token = params.get("token");
        if (!token) {
            setMsg("Missing token");
            setError(true);
            return;
        }
        verifyEmail(token).then(() => {
            setMsg("Email verified! You can now log in.");
        }).catch(() => {
            setMsg("Invalid or expired link. You can resend the verification email.");
            setError(true);
        });
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }, []);

    return (
        <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded shadow">
            <h2 className="text-xl font-bold mb-3">Verify Email</h2>
            <p className={error ? "text-red-600" : "text-green-600"}>{msg}</p>
            <div className="mt-4 flex gap-2">
                {!error ? (
                    <button className="bg-blue-600 text-white px-3 py-2 rounded" onClick={() => navigate("/login")}>
                        Go to Login
                    </button>
                ) : (
                    <Resend />
                )}
            </div>
        </div>
    )
}

function Resend() {
    const [email, setEmail] = useState("");
    const [msg, setMsg] = useState("");
    const [loading, setLoading] = useState(false);

    return (
        <form onSubmit={async (e) => {
            e.preventDefault();
            setLoading(true);
            try {
                await resendVerification(email);
                setMsg("Verification email sent. Please check your inbox.");
            } catch {
                setMsg("Unable to send. Check your email again.");
            } finally {
                setLoading(false);
            }
        }}>
            <input 
                className="border rounded p-2 mr-2"
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="you@example.com"
            />
            <button
                className="bg-gray-900 text-white px-3 py-2 rounded"
                disabled={loading}
            >
                {loading ? "Sending..." : "Resend"}
            </button>
            {msg && <p className="text-sm mt-2 text-gray-600">{msg}</p>}
        </form>
    );
}

export default VerifyEmail