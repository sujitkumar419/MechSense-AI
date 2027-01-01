import type { CopilotChatRequest, CopilotChatResponse } from '../types/copilot'

const API_URL = 'http://127.0.0.1:8000/api/v1'

export async function sendCopilotMessage(
  payload: CopilotChatRequest,
): Promise<CopilotChatResponse> {
  const response = await fetch(`${API_URL}/copilot/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    let message = `Copilot request failed (${response.status})`
    try {
      const error = await response.json()
      message = error.detail ?? message
    } catch {
      // Keep the default error message.
    }
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message))
  }

  return response.json() as Promise<CopilotChatResponse>
}