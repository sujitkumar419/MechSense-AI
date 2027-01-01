from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.knowledge import (
    KnowledgeDocumentResponse,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    KnowledgeSearchResult,
)
from app.services.knowledge import (
    create_knowledge_document,
    delete_knowledge_document,
    get_knowledge_document,
    list_knowledge_documents,
    search_knowledge,
)


router = APIRouter(prefix="/knowledge", tags=["Knowledge Management"])


@router.post(
    "/upload",
    response_model=KnowledgeDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_knowledge_document(
    title: str = Form(min_length=1, max_length=255),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    try:
        file_bytes = file.file.read()

        return create_knowledge_document(
            db=db,
            title=title,
            original_filename=file.filename or "document.pdf",
            content_type=file.content_type or "application/pdf",
            file_bytes=file_bytes,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    finally:
        file.file.close()


@router.get("", response_model=list[KnowledgeDocumentResponse])
def list_documents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return list_knowledge_documents(db, skip=skip, limit=limit)


@router.get(
    "/{document_id}",
    response_model=KnowledgeDocumentResponse,
)
def retrieve_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = get_knowledge_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge document not found.",
        )

    return document


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_knowledge_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = delete_knowledge_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Knowledge document not found.",
        )

    return None

@router.post(
    "/search",
    response_model=KnowledgeSearchResponse,
)
def semantic_search(
    search_data: KnowledgeSearchRequest,
    db: Session = Depends(get_db),
):
    results = search_knowledge(
        db,
        query=search_data.query,
        top_k=search_data.top_k,
    )

    return KnowledgeSearchResponse(
        query=search_data.query,
        results=[
            KnowledgeSearchResult(**result)
            for result in results
        ],
    )