export interface CopilotSource {
  document_id: number
  title: string
  chunk_index: number
}

export interface CopilotChatRequest {
  query: string
}

export interface CopilotChatResponse {
  query: string
  answer: string
  grounded: boolean
  sources: CopilotSource[]
}