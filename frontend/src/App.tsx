import { lazy, Suspense, useState } from 'react'
import { Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import { Activity, ArrowRight, Cpu, ShieldCheck, Zap } from 'lucide-react'
import './App.css'
import ProtectedRoute from './context/ProtectedRoute'
import { useAuth } from './context/AuthContext'
import { requestEmailOTP } from './services/authService'

const SpaceScene = lazy(() => import('./SpaceScene'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const MachineDetails = lazy(() => import('./pages/MachineDetails'))
const Knowledge = lazy(() => import('./pages/Knowledge'))
const Copilot = lazy(() => import('./pages/Copilot'))
const Agents = lazy(() => import('./pages/Agents'))

function LandingPage() {
  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [otpSent, setOtpSent] = useState(false)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const { verifyOTP } = useAuth()
  const navigate = useNavigate()

  const handleRequestOTP = async () => {
    setBusy(true)
    setError('')
    setMessage('')
    try {
      await requestEmailOTP(email)
      setOtpSent(true)
      setMessage('Verification code sent. Check your email.')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to send verification code. Check email service configuration.')
    } finally {
      setBusy(false)
    }
  }

  const handleVerifyOTP = async () => {
    setBusy(true)
    setError('')
    setMessage('')
    try {
      await verifyOTP(email, otp)
      navigate('/dashboard', { replace: true })
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Invalid or expired verification code.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="login-page">
      <div className="space-scene">
        <Suspense fallback={null}>
          <SpaceScene />
        </Suspense>
      </div>

      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-icon"><Activity size={23} /></span>
          <span>MECHSENSE<span className="brand-ai">.AI</span></span>
        </a>
        <div className="system-status"><span /> INDUSTRIAL INTELLIGENCE PLATFORM</div>
      </header>

      <section className="login-content">
        <div className="intro">
          <div className="eyebrow"><span /> THE FUTURE OF INDUSTRIAL INTELLIGENCE</div>
          <h1>Understand your<br /><span>machines.</span><br />Before they fail.</h1>
          <p className="intro-copy">
            Intelligent monitoring, predictive maintenance and AI-powered
            insights â€” bringing clarity to every signal your machines produce.
          </p>
          <div className="feature-list">
            <div><Activity /><span><b>Predictive intelligence</b><small>Identify potential machine failures</small></span></div>
            <div><Cpu /><span><b>Real-time monitoring</b><small>Understand machine health instantly</small></span></div>
            <div><ShieldCheck /><span><b>Maintenance knowledge</b><small>Make informed engineering decisions</small></span></div>
          </div>
        </div>

        <div className="login-card">
          <div className="card-symbol"><Zap size={25} /></div>
          <div className="card-kicker">SECURE ACCESS PORTAL</div>
          <h2>Welcome back.</h2>
          <p className="card-description">Sign in to access your industrial intelligence workspace.</p>

          <div className="otp-login-form">
            <label htmlFor="login-email">EMAIL ADDRESS</label>
            <input id="login-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" disabled={busy || otpSent} />
            {!otpSent ? (
              <button className="google-button" type="button" disabled={busy || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)} onClick={handleRequestOTP}>
                {busy ? 'Sending code...' : 'Continue with Email'}
                <ArrowRight size={17} />
              </button>
            ) : (
              <>
                <label htmlFor="login-otp">6-DIGIT VERIFICATION CODE</label>
                <input id="login-otp" type="text" inputMode="numeric" maxLength={6} value={otp} onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))} placeholder="Enter OTP" disabled={busy} />
                <button className="google-button" type="button" disabled={busy || otp.length !== 6} onClick={handleVerifyOTP}>
                  {busy ? 'Verifying...' : 'Verify and Sign In'}
                  <ArrowRight size={17} />
                </button>
                <button className="otp-back-button" type="button" disabled={busy} onClick={() => { setOtpSent(false); setOtp(''); setMessage(''); setError('') }}>Use a different email</button>
              </>
            )}
            {message && <p className="otp-success">{message}</p>}
            {error && <p className="otp-error">{error}</p>}
          </div>

          <div className="divider"><span>SECURE EMAIL VERIFICATION</span></div>

          <div className="security-note"><ShieldCheck size={17} /> Prototype Â· Engineering decision support only</div>
          <div className="card-footer">Demo access does not require authentication. Google sign-in is not enabled.</div>
        </div>
      </section>

      <footer className="bottom-bar">
        <span>MECHSENSE AI <i>â€¢</i> PREDICT. PREVENT. UNDERSTAND. IMPROVE.</span>
        <span className="live-status"><span /> SYSTEM INTERFACE ONLINE</span>
      </footer>
    </main>
  )
}

function App() {
  return (
    <Suspense fallback={<div className="route-loading">Loading workspace...</div>}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/machines/:machineId" element={<MachineDetails />} />
          <Route path="/knowledge" element={<Knowledge />} />
          <Route path="/copilot" element={<Copilot />} />
          <Route path="/agents" element={<Agents />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}

export default App
