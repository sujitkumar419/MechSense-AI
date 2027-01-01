import { api } from './api'

import type {
  KnowledgeDocument,
  KnowledgeSearchRequest,
  KnowledgeSearchResponse,
} from '../types/knowledge'

export const knowledgeService = {
  async getDocuments(): Promise<KnowledgeDocument[]> {
    const response = await api.get<KnowledgeDocument[]>('/knowledge')
    return response.data
  },

  async uploadDocument(title: string, file: File): Promise<KnowledgeDocument> {
    const formData = new FormData()
    formData.append('title', title)
    formData.append('file', file)

    const response = await api.post<KnowledgeDocument>(
      '/knowledge/upload',
      formData,
    )
    return response.data
  },

  async deleteDocument(documentId: number): Promise<void> {
    await api.delete(`/knowledge/${documentId}`)
  },

  async searchDocuments(
    payload: KnowledgeSearchRequest,
  ): Promise<KnowledgeSearchResponse> {
    const response = await api.post<KnowledgeSearchResponse>(
      '/knowledge/search',
      payload,
    )
    return response.data
  },
}
