from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings

from app.models.knowledge_document import KnowledgeDocument
from app.models.knowledge_chunk import KnowledgeChunk
from app.services.knowledge_processing import (
    extract_pdf_text,
    chunk_text,
    generate_embeddings,
)


STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "knowledge_documents"
MAX_FILE_SIZE = 20 * 1024 * 1024


def process_document(db: Session, document: KnowledgeDocument) -> KnowledgeDocument:
    file_path = STORAGE_DIR / document.stored_filename

    try:
        document.status = "processing"
        document.error_message = None
        db.commit()

        extracted_text = extract_pdf_text(file_path)
        chunks = chunk_text(extracted_text)

        if not chunks:
            raise ValueError("No usable text chunks found in PDF.")

        embeddings = generate_embeddings(chunks)

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding count does not match chunk count.")

        db.execute(
            delete(KnowledgeChunk).where(
                KnowledgeChunk.document_id == document.id
            )
        )

        db.add_all(
            [
                KnowledgeChunk(
                    document_id=document.id,
                    chunk_index=index,
                    content=content,
                    embedding=embedding,
                )
                for index, (content, embedding) in enumerate(
                    zip(chunks, embeddings)
                )
            ]
        )

        document.status = "processed"
        document.processed_at = datetime.now(timezone.utc)
        document.error_message = None

        db.commit()
        db.refresh(document)
        return document

    except Exception as exc:
        db.rollback()

        document = db.get(KnowledgeDocument, document.id)
        if document is not None:
            document.status = "failed"
            document.error_message = str(exc)[:2000]
            db.commit()
            db.refresh(document)

        raise


def create_knowledge_document(
    db: Session,
    title: str,
    original_filename: str,
    content_type: str,
    file_bytes: bytes,
) -> KnowledgeDocument:
    if not title.strip():
        raise ValueError("Document title cannot be empty.")

    if not file_bytes:
        raise ValueError("Uploaded PDF is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("PDF size cannot exceed 20 MB.")

    if not original_filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    if not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Uploaded file does not have a valid PDF signature.")

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}.pdf"
    file_path = STORAGE_DIR / stored_filename

    document = KnowledgeDocument(
        title=title.strip(),
        original_filename=Path(original_filename).name,
        stored_filename=stored_filename,
        content_type="application/pdf",
        file_size_bytes=len(file_bytes),
        status="uploaded",
    )

    try:
        file_path.write_bytes(file_bytes)
        db.add(document)
        db.commit()
        db.refresh(document)

    except Exception:
        db.rollback()
        if file_path.exists():
            file_path.unlink()
        raise

    return process_document(db, document)


def get_knowledge_document(
    db: Session,
    document_id: int,
) -> KnowledgeDocument | None:
    return db.get(KnowledgeDocument, document_id)


def delete_knowledge_document(
    db: Session,
    document_id: int,
) -> KnowledgeDocument | None:
    document = db.get(KnowledgeDocument, document_id)

    if document is None:
        return None

    file_path = STORAGE_DIR / document.stored_filename

    if file_path.resolve().parent != STORAGE_DIR.resolve():
        raise ValueError("Invalid document storage path.")

    db.execute(
        delete(KnowledgeChunk).where(
            KnowledgeChunk.document_id == document_id
        )
    )
    db.delete(document)
    db.commit()

    file_path.unlink(missing_ok=True)

    return document

def list_knowledge_documents(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[KnowledgeDocument]:
    statement = (
        select(KnowledgeDocument)
        .order_by(KnowledgeDocument.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def search_knowledge(
    db: Session,
    query: str,
    top_k: int = 5,
) -> list[dict]:
    query_embedding = generate_embeddings([query])[0]

    distance = KnowledgeChunk.embedding.cosine_distance(query_embedding)

    statement = (
        select(KnowledgeChunk, KnowledgeDocument, distance.label("distance"))
        .join(
            KnowledgeDocument,
            KnowledgeDocument.id == KnowledgeChunk.document_id,
        )
        .where(KnowledgeDocument.status == "processed")
        .order_by(distance)
        .limit(top_k)
    )

    if settings.knowledge_similarity_threshold is not None:
        statement = statement.where(
            distance <= 1.0 - settings.knowledge_similarity_threshold
        )

    rows = db.execute(statement).all()

    return [
        {
            "document_id": document.id,
            "title": document.title,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "distance": float(chunk_distance),
        }
        for chunk, document, chunk_distance in rows
    ]