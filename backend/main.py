
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from pathlib import Path
import tempfile

from backend.answer_service import answer_question
from backend.document_processor import process_document

app = FastAPI(
    title="LawLens API",
    description="AI-powered Legal Document Analysis System",
    version="1.0.0"
)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def read_root():
    return {"message": "LawLens API is running"}


@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        return answer_question(request.question)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer."
        )



@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    safe_filename = Path(file.filename).name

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

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir) / safe_filename
            temp_path.write_bytes(contents)

            chunks = process_document(temp_path)

        return {
            "message": "PDF uploaded and processed successfully",
            "filename": safe_filename,
            "chunks_processed": len(chunks)
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to process the uploaded PDF."
        )

    finally:
        await file.close()

