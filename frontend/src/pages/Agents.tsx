import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity,
  ArrowLeft,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Play,
  RefreshCw,
  ShieldCheck,
  XCircle,
} from 'lucide-react'

import { agentService } from '../services/agentService'
import type { AgentWorkflow } from '../services/agentService'
import { machineService } from '../services/machineService'
import type { Machine } from '../types/machine'
import './Agents.css'

function Agents() {
  const [machines, setMachines] = useState<Machine[]>([])
  const [workflows, setWorkflows] = useState<AgentWorkflow[]>([])
  const [machineId, setMachineId] = useState('')
  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)
  const [actionId, setActionId] = useState<number | null>(null)
  const [note, setNote] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)

  const loadData = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const [machineData, workflowData] = await Promise.all([
        machineService.getMachines(),
        agentService.getWorkflows(),
      ])

      setMachines(machineData)
      setWorkflows(workflowData)

      if (machineData.length > 0) {
        setMachineId((current) => current || String(machineData[0].id))
      }
    } catch {
      setError('Unable to load machines or agent workflows.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadData()
  }, [loadData])

  const createWorkflow = async () => {
    if (!machineId) return

    setCreating(true)
    setError(null)
    setMessage(null)

    try {
      await agentService.createWorkflow(Number(machineId))
      setMessage('Machine health review workflow executed successfully.')
      await loadData()
    } catch {
      setError('Workflow could not be created. Please try again.')
    } finally {
      setCreating(false)
    }
  }

  const reviewWorkflow = async (
    workflowId: number,
    decision: 'approved' | 'rejected',
  ) => {
    setActionId(workflowId)
    setError(null)
    setMessage(null)

    try {
      await agentService.submitApproval(workflowId, {
        decision,
        note: note.trim() || null,
      })
      setNote('')
      setMessage(`Workflow #${workflowId} ${decision}.`)
      await loadData()
    } catch {
      setError('Workflow approval could not be submitted.')
    } finally {
      setActionId(null)
    }
  }

  return (
    <main className="agents-page">
      <header className="agents-header">
        <div>
          <Link to="/dashboard" className="agents-back">
            <ArrowLeft size={16} /> Back to Dashboard
          </Link>
          <div className="agents-eyebrow">CONTROLLED AI WORKFLOWS</div>
          <h1>Agent Workflows</h1>
          <p>Review machine health reports and record engineering decisions.</p>
        </div>
        <button className="agents-refresh" onClick={() => void loadData()} disabled={loading}>
          <RefreshCw size={16} /> Refresh
        </button>
      </header>

      <section className="agents-create">
        <div className="agents-section-icon"><Play size={20} /></div>
        <div className="agents-create-copy">
          <h2>Machine Health Review</h2>
          <p>Generate a decision-support report using the latest available machine data.</p>
        </div>
        <div className="agents-create-actions">
          <select
            value={machineId}
            onChange={(event) => setMachineId(event.target.value)}
            disabled={creating || machines.length === 0}
            aria-label="Select machine"
          >
            {machines.map((machine) => (
              <option key={machine.id} value={machine.id}>
                {machine.machine_code} — {machine.name}
              </option>
            ))}
          </select>
          <button onClick={() => void createWorkflow()} disabled={creating || !machineId}>
            <Play size={16} /> {creating ? 'Running...' : 'Run Review'}
          </button>
        </div>
      </section>

      {error && <div className="agents-alert error">{error}</div>}
      {message && <div className="agents-alert success">{message}</div>}

      <section className="agents-list-section">
        <div className="agents-list-heading">
          <div>
            <span className="agents-eyebrow">EXECUTION HISTORY</span>
            <h2>Workflow Records</h2>
          </div>
          <span className="agents-count">{workflows.length} records</span>
        </div>

        {loading ? (
          <div className="agents-empty">Loading workflow records...</div>
        ) : workflows.length === 0 ? (
          <div className="agents-empty">
            <ClipboardCheck size={30} />
            <h3>No workflows yet</h3>
            <p>Run a machine health review to create the first workflow.</p>
          </div>
        ) : (
          <div className="agents-workflow-list">
            {workflows.map((workflow) => (
              <article className="agents-workflow-card" key={workflow.id}>
                <div className="agents-card-top">
                  <div>
                    <span className="agents-workflow-id">WORKFLOW #{workflow.id}</span>
                    <h3>{workflow.result?.machine?.name || `Machine #${workflow.machine_id}`}</h3>
                    <p>{workflow.workflow_type.replaceAll('_', ' ')}</p>
                  </div>
                  <div className="agents-statuses">
                    <span className={`agents-status ${workflow.status}`}>
                      <Activity size={13} /> {workflow.status}
                    </span>
                    <span className={`agents-status ${workflow.approval_status}`}>
                      <ShieldCheck size={13} /> {workflow.approval_status}
                    </span>
                  </div>
                </div>

                <div className="agents-result-grid">
                  <div>
                    <span>Machine status</span>
                    <strong>{workflow.result?.machine?.status || 'Unavailable'}</strong>
                  </div>
                  <div>
                    <span>Risk assessment</span>
                    <strong>{workflow.result?.risk_assessment || 'Unavailable'}</strong>
                  </div>
                  <div>
                    <span>Created</span>
                    <strong>{new Date(workflow.created_at).toLocaleString()}</strong>
                  </div>
                </div>

                {workflow.error_message && (
                  <div className="agents-alert error">{workflow.error_message}</div>
                )}

                {workflow.result?.limitations && (
                  <div className="agents-limitations">
                    <strong>Decision-support limitations</strong>
                    <ul>
                      {workflow.result.limitations.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {workflow.approval_note && (
                  <div className="agents-review-note">
                    <strong>Review note</strong>
                    <p>{workflow.approval_note}</p>
                  </div>
                )}

                {workflow.approval_status === 'pending' && workflow.status === 'completed' && (
                  <div className="agents-review">
                    <label htmlFor={`note-${workflow.id}`}>Engineer review note</label>
                    <textarea
                      id={`note-${workflow.id}`}
                      value={note}
                      onChange={(event) => setNote(event.target.value)}
                      maxLength={2000}
                      placeholder="Add an optional review note..."
                    />
                    <div className="agents-review-actions">
                      <button
                        className="approve"
                        disabled={actionId !== null}
                        onClick={() => void reviewWorkflow(workflow.id, 'approved')}
                      >
                        <CheckCircle2 size={16} /> Approve
                      </button>
                      <button
                        className="reject"
                        disabled={actionId !== null}
                        onClick={() => void reviewWorkflow(workflow.id, 'rejected')}
                      >
                        <XCircle size={16} /> Reject
                      </button>
                    </div>
                  </div>
                )}

                <div className="agents-card-footer">
                  <Clock size={14} />
                  {workflow.completed_at
                    ? `Completed ${new Date(workflow.completed_at).toLocaleString()}`
                    : 'Completion pending'}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <div className="agents-safety">
        <ShieldCheck size={18} />
        <span>Decision-support prototype only. Approval does not authorize automatic equipment control. Consequential maintenance decisions require qualified engineering review.</span>
      </div>
    </main>
  )
}

export default Agents
