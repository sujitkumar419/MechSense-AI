import { useCallback, useEffect, useState } from 'react'
import {
  BookOpen,
  FileText,
  Search,
  Upload,
  Trash2,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Clock,
} from 'lucide-react'
import { knowledgeService } from '../services/knowledgeService'
import type {
  KnowledgeDocument,
  KnowledgeSearchResult,
} from '../types/knowledge'
import './Knowledge.css'

function Knowledge() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([])
  const [title, setTitle] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<KnowledgeSearchResult[]>([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [searching, setSearching] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const loadDocuments = useCallback(async () => {
    try {
      setError('')
      const data = await knowledgeService.getDocuments()
      setDocuments(data)
    } catch {
      setError('Could not load knowledge documents. Check backend connection.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadDocuments()
  }, [loadDocuments])

  const handleUpload = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setSuccess('')

    if (!title.trim() || !file) {
      setError('Please enter a document title and select a PDF.')
      return
    }

    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are supported.')
      return
    }

    try {
      setUploading(true)
      await knowledgeService.uploadDocument(title.trim(), file)
      setTitle('')
      setFile(null)
      const fileInput = document.getElementById('knowledge-file') as HTMLInputElement | null
      if (fileInput) fileInput.value = ''
      setSuccess('Document uploaded successfully.')
      await loadDocuments()
    } catch {
      setError('Document upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (documentId: number) => {
    if (!window.confirm('Delete this knowledge document? This cannot be undone.')) return

    setError('')
    setSuccess('')
    try {
      await knowledgeService.deleteDocument(documentId)
      setSuccess('Document deleted successfully.')
      setDocuments((current) => current.filter((doc) => doc.id !== documentId))
      setResults((current) => current.filter((result) => result.document_id !== documentId))
    } catch {
      setError('Could not delete this document.')
    }
  }

  const handleSearch = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (query.trim().length < 3) {
      setError('Search query must contain at least 3 characters.')
      return
    }

    setError('')
    setSuccess('')
    try {
      setSearching(true)
      const response = await knowledgeService.searchDocuments({
        query: query.trim(),
        top_k: 5,
      })
      setResults(response.results)
    } catch {
      setError('Knowledge search failed. Check that documents are processed.')
    } finally {
      setSearching(false)
    }
  }

  const statusIcon = (status: KnowledgeDocument['status']) => {
    if (status === 'processed') return <CheckCircle2 size={15} />
    if (status === 'failed') return <AlertCircle size={15} />
    return <Clock size={15} />
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  return (
    <main className="knowledge-page">
      <header className="knowledge-header">
        <div>
          <span className="knowledge-eyebrow">INTELLIGENCE CENTER</span>
          <h1>Knowledge Management</h1>
          <p>Upload maintenance manuals and search your industrial knowledge base.</p>
        </div>
        <button className="knowledge-refresh" onClick={() => void loadDocuments()} disabled={loading}>
          <RefreshCw size={16} /> Refresh
        </button>
      </header>

      {error && <div className="knowledge-alert error"><AlertCircle size={17} />{error}</div>}
      {success && <div className="knowledge-alert success"><CheckCircle2 size={17} />{success}</div>}

      <section className="knowledge-stats">
        <article className="knowledge-stat">
          <BookOpen size={21} />
          <div><strong>{documents.length}</strong><span>Total documents</span></div>
        </article>
        <article className="knowledge-stat">
          <CheckCircle2 size={21} />
          <div><strong>{documents.filter((doc) => doc.status === 'processed').length}</strong><span>Processed</span></div>
        </article>
        <article className="knowledge-stat">
          <Clock size={21} />
          <div><strong>{documents.filter((doc) => doc.status === 'processing' || doc.status === 'uploaded').length}</strong><span>Pending</span></div>
        </article>
      </section>

      <section className="knowledge-grid">
        <article className="knowledge-panel">
          <div className="knowledge-panel-heading">
            <Upload size={19} />
            <div><h2>Upload document</h2><p>Add a PDF to your maintenance knowledge base.</p></div>
          </div>
          <form className="knowledge-upload-form" onSubmit={handleUpload}>
            <label htmlFor="knowledge-title">Document title</label>
            <input
              id="knowledge-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="e.g. Industrial Motor Maintenance Manual"
              maxLength={255}
              required
            />
            <label htmlFor="knowledge-file">PDF file</label>
            <input
              id="knowledge-file"
              type="file"
              accept=".pdf,application/pdf"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
              required
            />
            {file && <span className="knowledge-file-name">{file.name} · {formatSize(file.size)}</span>}
            <button type="submit" disabled={uploading}>
              <Upload size={16} /> {uploading ? 'Uploading...' : 'Upload PDF'}
            </button>
          </form>
        </article>

        <article className="knowledge-panel">
          <div className="knowledge-panel-heading">
            <Search size={19} />
            <div><h2>Semantic search</h2><p>Find relevant information across processed documents.</p></div>
          </div>
          <form className="knowledge-search-form" onSubmit={handleSearch}>
            <label htmlFor="knowledge-query">Ask your knowledge base</label>
            <textarea
              id="knowledge-query"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="e.g. What maintenance checks are recommended for the motor?"
              rows={4}
              minLength={3}
            />
            <button type="submit" disabled={searching}>
              <Search size={16} /> {searching ? 'Searching...' : 'Search knowledge'}
            </button>
          </form>
        </article>
      </section>

      <section className="knowledge-panel knowledge-documents">
        <div className="knowledge-section-heading">
          <div><h2>Knowledge documents</h2><p>Uploaded files and processing status</p></div>
          <span>{documents.length} documents</span>
        </div>

        {loading ? (
          <p className="knowledge-empty">Loading documents...</p>
        ) : documents.length === 0 ? (
          <div className="knowledge-empty"><FileText size={28} /><p>No documents uploaded yet.</p></div>
        ) : (
          <div className="knowledge-document-list">
            {documents.map((doc) => (
              <div className="knowledge-document" key={doc.id}>
                <div className="knowledge-document-icon"><FileText size={20} /></div>
                <div className="knowledge-document-info">
                  <strong>{doc.title}</strong>
                  <span>{doc.original_filename} · {formatSize(doc.file_size_bytes)}</span>
                  {doc.error_message && <small>{doc.error_message}</small>}
                </div>
                <span className={`knowledge-status ${doc.status}`}>
                  {statusIcon(doc.status)} {doc.status}
                </span>
                <button className="knowledge-delete" onClick={() => void handleDelete(doc.id)} aria-label={`Delete ${doc.title}`} title="Delete document">
                  <Trash2 size={17} />
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      {(results.length > 0 || (query.trim().length >= 3 && !searching)) && (
        <section className="knowledge-panel knowledge-results">
          <div className="knowledge-section-heading">
            <div><h2>Search results</h2><p>Top matching knowledge chunks</p></div>
            <span>{results.length} matches</span>
          </div>
          {results.length === 0 ? (
            <p className="knowledge-empty">No matching knowledge found. Try another query.</p>
          ) : results.map((result, index) => (
            <article className="knowledge-result" key={`${result.document_id}-${result.chunk_index}-${index}`}>
              <div className="knowledge-result-meta">
                <strong>{result.title}</strong>
                <span>Chunk {result.chunk_index + 1} · Similarity {(1 - result.distance).toFixed(3)}</span>
              </div>
              <p>{result.content}</p>
            </article>
          ))}
        </section>
      )}
    </main>
  )
}

export default Knowledge
