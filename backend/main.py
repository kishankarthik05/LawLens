from pathlib import Path
import hashlib

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.answer_service import answer_question
from backend.document_processor import process_document


app = FastAPI(
    title="LawLens API",
    description="AI-powered Legal Document Analysis System",
    version="1.0.0"
)

# Persistent document storage
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


class QuestionRequest(BaseModel):
    question: str
    document_id: str


@app.get("/")
def home():
    return {
        "message": "Welcome to LawLens API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Document-specific Groq AI question answering
@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        return answer_question(
            query=request.question,
            document_id=request.document_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer."
        )


# PDF upload and processing
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_FOLDER / safe_filename
    created_new_file = False

    try:
        contents = await file.read()

        if not contents.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF."
            )

        if len(contents) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 20 MB."
            )

        if file_path.exists():
            if file_path.read_bytes() != contents:
                raise HTTPException(
                    status_code=409,
                    detail="A different document with this filename already exists."
                )
        else:
            file_path.write_bytes(contents)
            created_new_file = True

        processed = process_document(file_path)
        chunks = processed["chunks"]

        return {
            "message": "PDF uploaded and processed successfully.",
            "filename": safe_filename,
            "document_id": processed["document_id"],
            "total_chunks": len(chunks),
            "chunks": chunks
        }

    except HTTPException:
        raise

    except Exception:
        # Never delete an existing document during a failed re-upload.
        if created_new_file and file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Failed to process the uploaded PDF."
        )

    finally:
        await file.close()


# List uploaded documents
@app.get("/documents")
def list_documents():
    documents = []

    for pdf_file in UPLOAD_FOLDER.glob("*.pdf"):
        document_id = hashlib.sha256(
            pdf_file.read_bytes()
        ).hexdigest()

        documents.append({
            "filename": pdf_file.name,
            "document_id": document_id,
            "file_size_bytes": pdf_file.stat().st_size
        })

    return {
        "total_documents": len(documents),
        "documents": documents
    }


# Delete an uploaded document
@app.delete("/documents/{filename}")
def delete_document(filename: str):
    safe_filename = Path(filename).name

    if safe_filename != filename or not safe_filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename."
        )

    file_path = UPLOAD_FOLDER / safe_filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path.unlink()

    return {
        "message": "Document deleted successfully.",
        "filename": safe_filename
    }


# Get document information
@app.get("/documents/{filename}")
def get_document(filename: str):
    safe_filename = Path(filename).name

    if safe_filename != filename or not safe_filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename."
        )

    file_path = UPLOAD_FOLDER / safe_filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    document_id = hashlib.sha256(
        file_path.read_bytes()
    ).hexdigest()

    return {
        "filename": safe_filename,
        "document_id": document_id,
        "file_size_bytes": file_path.stat().st_size,
        "status": "available"
    }
