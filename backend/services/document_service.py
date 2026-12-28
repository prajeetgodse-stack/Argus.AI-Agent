
from io import BytesIO
from uuid import uuid4
from pathlib import Path

from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from PIL import Image
import pytesseract


# Local document storage directory
STORAGE_DIR = (
    Path(__file__).resolve().parents[1]
    / "storage"
    / "documents"
)

STORAGE_DIR.mkdir(parents=True, exist_ok=True)


# Temporary in-memory document metadata and extracted text
documents = {}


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


# Store original file and extracted text
def save_document(
    filename: str,
    content: str,
    user_id: str,
    file_content: bytes
):

    document_id = str(uuid4())

    # Generate a safe, unique filename
    extension = Path(filename).suffix.lower()
    stored_filename = f"{document_id}{extension}"
    file_path = STORAGE_DIR / stored_filename

    # Save original uploaded file
    file_path.write_bytes(file_content)

    document = {
        "id": document_id,
        "filename": Path(filename).name,
        "content": content,
        "user_id": user_id,
        "storage_path": str(file_path),
        "file_size_bytes": len(file_content)
    }

    documents[document_id] = document

    return document


# Retrieve a document only if the requesting user owns it
def get_document(document_id: str, user_id: str):

    document = documents.get(document_id)

    if document is None or document["user_id"] != user_id:
        return None

    return document


# Retrieve documents belonging to a particular user
def get_all_documents(user_id: str):

    return [
        document
        for document in documents.values()
        if document["user_id"] == user_id
    ]


# Delete a document and its original file
def delete_document(document_id: str, user_id: str):

    document = get_document(document_id, user_id)

    if document is None:
        return False

    file_path = Path(document["storage_path"])

    if file_path.exists():
        file_path.unlink()

    del documents[document_id]

    return True
