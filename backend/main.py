from pathlib import Path
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException
from document_processor import process_document

app = FastAPI(
    title="LawLens API",
    description="AI-powered document analysis system",
    version="1.0.0"
)

UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)


@app.get("/")
def home():
    return {
        "message": "Welcome to LawLens API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    safe_filename = Path(file.filename).name
    file_path = UPLOAD_FOLDER / safe_filename

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        chunks = process_document(file_path)

        return {
            "message": "PDF uploaded and processed successfully.",
            "filename": safe_filename,
            "total_chunks": len(chunks),
            "chunks": chunks
        }

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:
        await file.close()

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
