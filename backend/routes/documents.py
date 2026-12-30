
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.dependencies.auth import get_current_user

from backend.services.document_service import (
    extract_document_text,
    save_document,
    get_document,
    get_all_documents,
    delete_document,
    SUPPORTED_EXTENSIONS
)

from backend.services.document_qa_service import (
    answer_document_question
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


# Maximum upload size: 50 MB
MAX_FILE_SIZE = 50 * 1024 * 1024


class DocumentQuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=10000
    )


# Upload and process a document
@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        filename = file.filename or ""
        extension = Path(filename).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format."
            )

        file_content = await file.read(MAX_FILE_SIZE + 1)

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 50 MB limit."
            )

        extracted_text = extract_document_text(
            file_content,
            filename
        )

        document = save_document(
            filename,
            extracted_text,
            current_user,
            file_content,
            db
        )

        return {
            "message": "Document uploaded and processed successfully.",
            "document_id": document["id"],
            "filename": document["filename"],
            "file_type": extension,
            "file_size_bytes": document["file_size_bytes"],
            "characters_extracted": len(extracted_text)
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(e)}"
        )

    finally:
        await file.close()


# List documents belonging to the logged-in user
@router.get("/")
def list_documents(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    all_documents = get_all_documents(
        current_user,
        db
    )

    return {
        "total_documents": len(all_documents),
        "documents": [
            {
                "document_id": doc["id"],
                "filename": doc["filename"],
                "file_size_bytes": doc["file_size_bytes"],
                "characters_extracted": doc["characters_extracted"]
            }
            for doc in all_documents
        ]
    }


# Retrieve a specific document's extracted text
@router.get("/{document_id}")
def retrieve_document(
    document_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    document = get_document(
        document_id,
        current_user,
        db
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "document_id": document["id"],
        "filename": document["filename"],
        "content": document["content"],
        "characters_extracted": document["characters_extracted"]
    }


# Download the original uploaded document
@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    document = get_document(
        document_id,
        current_user,
        db
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = Path(document["storage_path"])

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Original document file not found."
        )

    return FileResponse(
        path=file_path,
        filename=document["filename"],
        media_type="application/octet-stream"
    )


# Ask questions about an uploaded document
@router.post("/{document_id}/ask")
def ask_document_question(
    document_id: str,
    request: DocumentQuestionRequest,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:
        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty."
            )

        return answer_document_question(
            document_id,
            question,
            current_user,
            db
        )

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document question failed: {str(e)}"
        )


# Delete a document and its original file
@router.delete("/{document_id}")
def remove_document(
    document_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    deleted = delete_document(
        document_id,
        current_user,
        db
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "message": "Document deleted successfully.",
        "document_id": document_id
    }
