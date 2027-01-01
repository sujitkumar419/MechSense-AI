export type KnowledgeDocumentStatus =
  | 'uploaded'
  | 'processing'
  | 'processed'
  | 'failed'

export interface KnowledgeDocument {
  id: number
  title: string
  original_filename: string
  content_type: string
  file_size_bytes: number
  status: KnowledgeDocumentStatus
  error_message: string | null
  created_at: string
  processed_at: string | null
}

export interface KnowledgeSearchRequest {
  query: string
  top_k: number
}

export interface KnowledgeSearchResult {
  document_id: number
  title: string
  chunk_index: number
  content: string
  distance: number
}

export interface KnowledgeSearchResponse {
  query: string
  results: KnowledgeSearchResult[]
}
