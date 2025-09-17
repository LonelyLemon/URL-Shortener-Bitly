import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { login, loginVerify } from "../api/authApi";
import { getUser, requestPasswordReset } from "../../user/api/userApi";

const Login: React.FC = () => {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [remember, setRemember] = useState(false);

    const [otpOpen, setOtpOpen] = useState(false);
    const [userId, setUserId] = useState("");
    const [otp, setOtp] = useState("");
    const [error, setError] = useState('');

    const [resetOpen, setResetOpen] = useState(false);
    const [resetEmail, setResetEmail] = useState('');
    const [resetStatus, setResetStatus] = useState<'idle'|'loading'|'success'|'error'>('idle');
    const [resetMsg, setResetMsg] = useState('');

    const { login: authLogin } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setError('');
        try {
            const data = await login({ email: email.trim().toLowerCase(), password });
            if ("otp_required" in data && data.otp_required && data.user_id) {
                setUserId(data.user_id);
                setOtpOpen(true);
                return;
            }
            if ("access_token" in data && "refresh_token" in data) {
                authLogin(data.access_token, data.refresh_token, {
                    user_id: "",
                    email: email.trim().toLowerCase(),
                    username: "",
                });
                const userData = await getUser();
                authLogin(data.access_token, data.refresh_token, {
                    user_id: userData.user_id,
                    email: userData.email,
                    username: userData.username,
                });
                navigate("/");
                return;
            }
            setError("Unexpected login response. Please try again.");
        } catch {
            setError('Invalid email or password !');
        }
    };

    const handleVerify = async (e: FormEvent) => {
        e.preventDefault();
        setError("");
        try {
            const tokens = await loginVerify({ user_id: userId, code: otp.trim(), remember });
            authLogin(tokens.access_token, tokens.refresh_token, { 
                user_id: "", 
                email: email.trim().toLowerCase(), 
                username: "",
            });

            const userData = await getUser();
            authLogin(tokens.access_token, tokens.refresh_token, {
                user_id: userData.user_id,
                email: userData.email,
                username: userData.username,
            });
            navigate("/");
        } catch (err) {
            console.log("OTP Verify failed: ", err);
            setError("Invalid or expired code. Please try again.");
        }
    };

    const handleForgotPassword = async (e: FormEvent) => {
        e.preventDefault();
        setResetStatus('loading');
        setResetMsg('');
        try {
            await requestPasswordReset(resetEmail || email);
            setResetStatus('success');
            setResetMsg('A reset link has been sent.');
        } catch (err) {
            console.error('Reset request failed: ', err);
            setResetStatus('error');
            setResetMsg('Unable to send reset email. Please try again.');
        }   
    };

    return (
        <div className="max-w-md mx-auto mt-10 p-6 bg-white rounded-lg shadow">
            <h2 className="text-2xl font-bold text-center mb-4">Login</h2>
            {error && <p className="text-red-500 mb-4">{error}</p>}
            <form onSubmit={handleSubmit}>
                <div className="mb-4">
                <label className="block mb-1">Email</label>
                <input
                    type="email"
                    value={email}    
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="Enter email"
                    className="w-full p-2 border rounded"
                />
                </div>
                <div className="mb-4">
                    <label className="block mb-1">Password</label>
                    <input
                        type="password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        placeholder="Enter your password"
                        className="w-full p-2 border rounded"
                    />
                </div>
                <div>
                    <button type="submit" className="w-full bg-blue-600 text-white p-2 rounded hover:bg-blue-700">
                        Login
                    </button>
                    <button 
                        type="button"
                        onClick={() => setResetOpen((v) => !v)}
                        className="text-sm text-blue-600 hover:underline"
                    >
                        Forget Password ?
                    </button>
                </div>
            </form>
            {otpOpen && (
                <form onSubmit={handleVerify} className="mt-6 border-t pt-4">
                    <h3 className="font-semibold mb-2">Enter the 6-digit code that was sent to your email</h3>
                    <div className="flex-gap-2">
                        <input 
                            type="text"
                            inputMode="numeric"
                            maxLength={6}
                            value={otp}
                            onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                            className="w-40 p-2 border rounded tracking-widest text-center text-lg"
                            placeholder="••••••"
                        />
                        <button
                            type="submit"
                            className="flex-1 bg-green-600 text-white p-2 rounded hover:bg-green-700 disabled:opacity-60"
                            disabled={otp.length !== 6}
                        >
                            Verify
                        </button>
                    </div>
                    <p className="text-xs text-gray-500 mt-2">The code will expire in 5 minutes</p>
                    <label className="flex items-center gap-2 mt-2">
                        <input
                            type="checkbox"
                            checked={remember}
                            onChange={(e) => setRemember(e.target.checked)}
                        />
                        Remember this device for 30 days
                    </label>
                </form>
            )}
            {resetOpen && (
                <form onSubmit={handleForgotPassword} className="mt-4 border-t pt-4">
                    <label className="block mb-1 text-sm">Reset email</label>
                    <input
                        type="email"
                        value={resetEmail}
                        onChange={(e) => setResetEmail(e.target.value)}
                        placeholder="Enter your email to reset"
                        className="w-full p-2 border rounded mb-3"
                    />
                    <button
                        type="submit"
                        className="w-full bg-gray-800 text-white p-2 rounded hover:bg-gray-900 disabled:opacity-60"
                        disabled={resetStatus === 'loading'}
                    >
                        {resetStatus === 'loading' ? 'Sending…' : 'Send reset link'}
                    </button>

                    {resetMsg && (
                        <p
                            className={`mt-3 text-sm ${
                                resetStatus === 'success' ? 'text-green-600' :
                                resetStatus === 'error' ? 'text-red-600' : 'text-gray-600'
                            }`}
                        >
                            {resetMsg}
                        </p>
                    )}
                </form>
            )}
        </div>
    );
};

export default Login