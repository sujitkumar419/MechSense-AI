import { api } from './api'

export interface AgentWorkflow {
  id: number
  machine_id: number
  workflow_type: string
  status: string
  input_data: Record<string, unknown>
  result: {
    machine?: {
      id: number
      machine_code: string
      name: string
      machine_type: string
      status: string
    }
    latest_sensor_reading?: Record<string, unknown> | null
    latest_prediction?: Record<string, unknown> | null
    risk_assessment?: string
    limitations?: string[]
  } | null
  error_message: string | null
  approval_status: string
  approval_note: string | null
  reviewed_at: string | null
  created_at: string
  completed_at: string | null
}

export interface WorkflowApproval {
  decision: 'approved' | 'rejected'
  note?: string | null
}

export const agentService = {
  async getWorkflows(): Promise<AgentWorkflow[]> {
    const response = await api.get<AgentWorkflow[]>('/agents/workflows')
    return response.data
  },

  async createWorkflow(machineId: number): Promise<AgentWorkflow> {
    const response = await api.post<AgentWorkflow>('/agents/workflows', {
      machine_id: machineId,
      workflow_type: 'machine_health_review',
    })
    return response.data
  },

  async submitApproval(
    workflowId: number,
    payload: WorkflowApproval,
  ): Promise<AgentWorkflow> {
    const response = await api.post<AgentWorkflow>(
      `/agents/workflows/${workflowId}/approval`,
      payload,
    )
    return response.data
  },
}
