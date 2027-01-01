import { lazy, Suspense } from 'react'
import { Link, Navigate, Route, Routes } from 'react-router-dom'
import { Activity, ArrowRight, Cpu, ShieldCheck, Zap } from 'lucide-react'
import './App.css'

const SpaceScene = lazy(() => import('./SpaceScene'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const MachineDetails = lazy(() => import('./pages/MachineDetails'))
const Knowledge = lazy(() => import('./pages/Knowledge'))
const Copilot = lazy(() => import('./pages/Copilot'))
const Agents = lazy(() => import('./pages/Agents'))

function LandingPage() {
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
            insights — bringing clarity to every signal your machines produce.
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

          <button className="google-button" type="button" disabled title="Google OAuth credentials are not configured yet">
            <span className="google-g">G</span>
            Continue with Google
            <ArrowRight size={17} />
          </button>
          <p className="oauth-note">Google authentication will be enabled after OAuth credentials are configured.</p>

          <div className="divider"><span>OR EXPLORE THE PLATFORM</span></div>

          <Link className="demo-button" to="/dashboard">
            <span>Open Demo Workspace</span>
            <ArrowRight size={17} />
          </Link>

          <div className="security-note"><ShieldCheck size={17} /> Prototype · Engineering decision support only</div>
          <div className="card-footer">Demo access does not require authentication. Google sign-in is not enabled.</div>
        </div>
      </section>

      <footer className="bottom-bar">
        <span>MECHSENSE AI <i>•</i> PREDICT. PREVENT. UNDERSTAND. IMPROVE.</span>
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
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/machines/:machineId" element={<MachineDetails />} />
        <Route path="/knowledge" element={<Knowledge />} />
        <Route path="/copilot" element={<Copilot />} />
        <Route path="/agents" element={<Agents />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}

export default App
