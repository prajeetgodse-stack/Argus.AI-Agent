
from io import BytesIO
from uuid import UUID, uuid4
from pathlib import Path

from sqlalchemy.orm import Session as DBSession

from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from PIL import Image
import pytesseract

from backend.models.document import Document as DocumentModel
from backend.models.document_chunk import DocumentChunk


# Local document storage directory
STORAGE_DIR = (
    Path(__file__).resolve().parents[1]
    / "storage"
    / "documents"
)

STORAGE_DIR.mkdir(parents=True, exist_ok=True)


# Supported file formats
SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".docx",
    ".xlsx",
    ".csv",
    ".pptx",
    ".png",
    ".jpg",
    ".jpeg"
}


# Extract text from uploaded documents
def extract_document_text(file_content: bytes, filename: str) -> str:

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    text = ""

    if extension == ".pdf":
        reader = PdfReader(BytesIO(file_content))

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension == ".txt":
        text = file_content.decode("utf-8")

    elif extension == ".docx":
        doc = Document(BytesIO(file_content))

        paragraphs = [
            paragraph.text for paragraph in doc.paragraphs
        ]

        text = "\n".join(paragraphs)

        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

    elif extension == ".xlsx":
        workbook = load_workbook(
            BytesIO(file_content),
            data_only=True
        )

        extracted_data = []

        for sheet in workbook.worksheets:
            extracted_data.append(f"Sheet: {sheet.title}")

            for row in sheet.iter_rows(values_only=True):
                values = [
                    str(value) if value is not None else ""
                    for value in row
                ]

                extracted_data.append(" | ".join(values))

        text = "\n".join(extracted_data)

    elif extension == ".csv":
        text = file_content.decode("utf-8-sig")

    elif extension == ".pptx":
        presentation = Presentation(BytesIO(file_content))
        extracted_slides = []

        for slide_number, slide in enumerate(
            presentation.slides, start=1
        ):
            extracted_slides.append(f"Slide {slide_number}")

            for shape in slide.shapes:

                if shape.has_text_frame:
                    extracted_slides.append(shape.text)

                if shape.has_table:
                    for row in shape.table.rows:
                        extracted_slides.append(
                            " | ".join(
                                cell.text for cell in row.cells
                            )
                        )

        text = "\n".join(extracted_slides)

    elif extension in {".png", ".jpg", ".jpeg"}:
        image = Image.open(BytesIO(file_content))
        text = pytesseract.image_to_string(image)

    if not text.strip():
        raise ValueError("No readable text found in the document.")

    return text


# Split extracted text into overlapping chunks
def split_document_into_chunks(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 200
):

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    start = 0
    step = chunk_size - overlap

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += step

    return chunks


# Store original file, metadata and extracted text chunks
def save_document(
    filename: str,
    content: str,
    user_id: str,
    file_content: bytes,
    db: DBSession
):

    document_id = uuid4()

    extension = Path(filename).suffix.lower()
    stored_filename = f"{document_id}{extension}"
    file_path = STORAGE_DIR / stored_filename

    chunks = split_document_into_chunks(content)

    document = DocumentModel(
        id=document_id,
        user_id=UUID(str(user_id)),
        filename=Path(filename).name,
        file_path=str(file_path),
        file_type=extension,
        file_size_bytes=len(file_content),
        characters_extracted=len(content)
    )

    try:
        # Save original uploaded file
        file_path.write_bytes(file_content)

        # Save document metadata
        db.add(document)

        # Save extracted text chunks
        for index, chunk_content in enumerate(chunks):

            chunk = DocumentChunk(
                id=uuid4(),
                document_id=document_id,
                chunk_index=index,
                chunk_content=chunk_content
            )

            db.add(chunk)

        db.commit()
        db.refresh(document)

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    return {
        "id": str(document.id),
        "filename": document.filename,
        "content": content,
        "user_id": str(document.user_id),
        "storage_path": document.file_path,
        "file_size_bytes": document.file_size_bytes,
        "characters_extracted": document.characters_extracted
    }


# Retrieve a document only if the requesting user owns it
def get_document(
    document_id: str,
    user_id: str,
    db: DBSession
):

    try:
        document_uuid = UUID(str(document_id))
        user_uuid = UUID(str(user_id))

    except (ValueError, TypeError):
        return None

    document = db.query(DocumentModel).filter(
        DocumentModel.id == document_uuid,
        DocumentModel.user_id == user_uuid
    ).first()

    if document is None:
        return None

    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document_uuid
    ).order_by(
        DocumentChunk.chunk_index.asc()
    ).all()

    # Reconstruct original text without duplicated overlap
    content = ""

    for index, chunk in enumerate(chunks):

        if index == 0:
            content = chunk.chunk_content

        else:
            content += chunk.chunk_content[200:]

    return {
        "id": str(document.id),
        "filename": document.filename,
        "content": content,
        "user_id": str(document.user_id),
        "storage_path": document.file_path,
        "file_size_bytes": document.file_size_bytes,
        "characters_extracted": document.characters_extracted
    }


# Retrieve documents belonging to a particular user
def get_all_documents(
    user_id: str,
    db: DBSession
):

    try:
        user_uuid = UUID(str(user_id))

    except (ValueError, TypeError):
        return []

    documents = db.query(DocumentModel).filter(
        DocumentModel.user_id == user_uuid
    ).order_by(
        DocumentModel.created_at.desc()
    ).all()

    return [
        {
            "id": str(document.id),
            "filename": document.filename,
            "file_size_bytes": document.file_size_bytes,
            "characters_extracted": document.characters_extracted,
            "storage_path": document.file_path
        }
        for document in documents
    ]


# Delete a document and its original file
def delete_document(
    document_id: str,
    user_id: str,
    db: DBSession
):

    document = get_document(
        document_id,
        user_id,
        db
    )

    if document is None:
        return False

    file_path = Path(document["storage_path"])

    try:
        db_document = db.query(DocumentModel).filter(
            DocumentModel.id == UUID(str(document_id)),
            DocumentModel.user_id == UUID(str(user_id))
        ).first()

        if db_document is None:
            return False

        # Delete database record.
        # Associated chunks are deleted through ON DELETE CASCADE.
        db.delete(db_document)
        db.commit()

        # Delete original uploaded file
        if file_path.exists():
            file_path.unlink()

        return True

    except Exception:
        db.rollback()
        raise
