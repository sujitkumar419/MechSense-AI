import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Activity,
  AlertTriangle,
  Cpu,
  LayoutDashboard,
  LogOut,
  BookOpen,
  Bot,
  RefreshCw,
  Settings,
  ShieldCheck,
  Wrench,
  Workflow,
} from 'lucide-react'

import { machineService } from '../services/machineService'
import { useAuth } from '../context/AuthContext'
import type { Machine } from '../types/machine'
import './Dashboard.css'

function Dashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await logout()
    } finally {
      navigate('/login', { replace: true })
    }
  }
  const [machines, setMachines] = useState<Machine[]>([])
  const [sensorReadingCount, setSensorReadingCount] = useState<number | null>(null)
  const [failurePredictionCount, setFailurePredictionCount] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadMachines = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await machineService.getMachines()
      setMachines(data)

      const metrics = await Promise.all(
        data.map((machine) =>
          machineService.getMachineMetrics(machine.id).catch(() => null),
        ),
      )

      const healthData = await Promise.all(
        data.map((machine) =>
          machineService.getMachineHealth(machine.id).catch(() => null),
        ),
      )

      setFailurePredictionCount(
        healthData.every((item) => item !== null)
          ? healthData.filter((item) => item?.latest_prediction !== null).length
          : null,
      )

      if (metrics.every((item) => item !== null)) {
        setSensorReadingCount(
          metrics.reduce((total, item) => total + (item?.reading_count ?? 0), 0),
        )
      } else {
        setSensorReadingCount(null)
      }
    } catch {
      setError('Unable to connect to the backend. Check whether the API server is running.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true

    const loadDashboard = async () => {
      try {
        const data = await machineService.getMachines()
        if (!active) return

        setMachines(data)

        const metrics = await Promise.all(
          data.map((machine) =>
            machineService.getMachineMetrics(machine.id).catch(() => null),
          ),
        )

        const healthData = await Promise.all(
          data.map((machine) =>
            machineService.getMachineHealth(machine.id).catch(() => null),
          ),
        )

        if (!active) return

        setFailurePredictionCount(
          healthData.every((item) => item !== null)
            ? healthData.filter((item) => item?.latest_prediction !== null).length
            : null,
        )

        setSensorReadingCount(
          metrics.every((item) => item !== null)
            ? metrics.reduce((total, item) => total + (item?.reading_count ?? 0), 0)
            : null,
        )
      } catch {
        if (active) {
          setError('Unable to connect to the backend. Check whether the API server is running.')
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    void loadDashboard()

    return () => {
      active = false
    }
  }, [])

  return (
    <main className="dashboard-shell">
      <aside className="dashboard-sidebar">
        <a className="dashboard-brand" href="/">
          <span className="dashboard-brand-icon"><Activity size={22} /></span>
          <span>MECHSENSE<span>.AI</span></span>
        </a>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          <a className="sidebar-link active" href="#overview">
            <LayoutDashboard size={18} />
            Overview
          </a>
          <a className="sidebar-link" href="#machines">
            <Cpu size={18} />
            Machines
          </a>
          <a className="sidebar-link" href="#alerts">
            <AlertTriangle size={18} />
            Alerts
          </a>
          <Link className="sidebar-link" to="/knowledge">
            <BookOpen size={18} />
            Knowledge Base
          </Link>
          <Link className="sidebar-link" to="/copilot">
            <Bot size={18} />
            Industrial Copilot
          </Link>
          <Link className="sidebar-link" to="/agents">
            <Workflow size={18} />
            Agent Workflows
          </Link>
          <a className="sidebar-link" href="#maintenance">
            <Wrench size={18} />
            Maintenance
          </a>
        </nav>

        <div className="sidebar-bottom">
          <a className="sidebar-link" href="#settings">
            <Settings size={18} />
            Settings
          </a>
          <div className="workspace-tag">
            <ShieldCheck size={17} />
            <span>DEMO WORKSPACE</span>
          </div>
        </div>
      </aside>

      <section className="dashboard-main" id="overview">
        <header className="dashboard-header">
          <div>
            <div className="dashboard-eyebrow">INDUSTRIAL INTELLIGENCE</div>
            <h1>Operations Overview</h1>
            <p>Monitor machine health and maintenance intelligence.</p>
          </div>

          <div className="dashboard-header-actions">
            <div className="dashboard-user">
              <span className="dashboard-user-avatar">
                {(user?.full_name || user?.email || 'U').charAt(0).toUpperCase()}
              </span>
              <div>
                <strong>{user?.full_name || 'User'}</strong>
                <span>{user?.email || 'Authenticated user'}</span>
              </div>
            </div>

            <button
              className="refresh-button"
              type="button"
              onClick={() => void loadMachines()}
              disabled={loading}
            >
              <RefreshCw size={16} className={loading ? 'refresh-spin' : ''} />
              Refresh
            </button>

            <button
              className="logout-button"
              type="button"
              onClick={() => void handleLogout()}
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </header>

        <div className="dashboard-status">
          <span className="status-indicator" />
          API CONNECTION
          <strong>{error ? 'DISCONNECTED' : loading ? 'CONNECTING' : 'CONNECTED'}</strong>
        </div>

        <section className="overview-grid">
          <article className="overview-card">
            <div className="overview-card-label">REGISTERED MACHINES</div>
            <div className="overview-card-value">
              {loading ? 'â€”' : machines.length}
            </div>
            <div className="overview-card-note">Machines in your workspace</div>
          </article>

          <article className="overview-card">
            <div className="overview-card-label">SENSOR READINGS</div>
            <div className="overview-card-value">
              {sensorReadingCount === null ? 'â€”' : sensorReadingCount}
            </div>
            <div className="overview-card-note">Total recorded sensor readings</div>
          </article>

          <article className="overview-card">
            <div className="overview-card-label">FAILURE PREDICTIONS</div>
            <div className="overview-card-value">
              {failurePredictionCount === null ? 'â€”' : failurePredictionCount}
            </div>
            <div className="overview-card-note">Machines with saved failure predictions</div>
          </article>
        </section>

        <section className="machine-section" id="machines">
          <div className="section-heading">
            <div>
              <div className="dashboard-eyebrow">ASSET MANAGEMENT</div>
              <h2>Registered Machines</h2>
            </div>
            <span className="machine-count">
              {machines.length} {machines.length === 1 ? 'MACHINE' : 'MACHINES'}
            </span>
          </div>

          {loading && (
            <div className="dashboard-message">
              <RefreshCw size={20} className="refresh-spin" />
              Loading machine data...
            </div>
          )}

          {!loading && error && (
            <div className="dashboard-message error-message">
              <AlertTriangle size={20} />
              <span>{error}</span>
              <button type="button" onClick={() => void loadMachines()}>
                Retry
              </button>
            </div>
          )}

          {!loading && !error && machines.length === 0 && (
            <div className="dashboard-message">
              No machines registered yet.
            </div>
          )}

          {!loading && !error && machines.length > 0 && (
            <div className="machine-list">
              {machines.map((machine) => (
                <Link className="machine-card" key={machine.id} to={`/machines/${machine.id}`}>
                  <div className="machine-card-icon">
                    <Cpu size={23} />
                  </div>

                  <div className="machine-card-info">
                    <h3>{machine.name}</h3>
                    <p>{machine.machine_code} Â· {machine.machine_type}</p>
                  </div>

                  <span className={`machine-status status-${machine.status}`}>
                    <span />
                    {machine.status.toUpperCase()}
                  </span>
                </Link>
              ))}
            </div>
          )}
        </section>

        <footer className="dashboard-footer">
          MECHSENSE.AI <span>Â·</span> PREDICT. PREVENT. UNDERSTAND. IMPROVE.
          <span className="footer-prototype">PROTOTYPE Â· DECISION SUPPORT ONLY</span>
        </footer>
      </section>
    </main>
  )
}

export default Dashboard
