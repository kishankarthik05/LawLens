
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.answer_service import answer_question
from backend.document_processor import process_document

import shutil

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


@app.get("/")
def read_root():
    return {
        "message": "LawLens API is running",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Groq AI question answering
@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        return answer_question(request.question)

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
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_FOLDER / safe_filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="A document with this filename already exists."
        )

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

        file_path.write_bytes(contents)

        chunks = process_document(file_path)

        return {
            "message": "PDF uploaded and processed successfully.",
            "filename": safe_filename,
            "chunks_processed": len(chunks),
            "total_chunks": len(chunks)
        }

    except HTTPException:
        raise

    except Exception:
        if file_path.exists():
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
        documents.append({
            "filename": pdf_file.name,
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

    return {
        "filename": safe_filename,
        "file_size_bytes": file_path.stat().st_size,
        "status": "available"
    }
