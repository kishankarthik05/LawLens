# LawLens - Member 1: PDF Processing and Document Management

## 1. Responsibilities

Member 1 is responsible for:
- Extracting text from PDF documents.
- Preserving page numbers.
- Dividing extracted text into smaller chunks.
- Processing documents for the RAG pipeline.
- Uploading PDF documents.
- Listing uploaded documents.
- Retrieving individual document information.
- Deleting uploaded documents.

## 2. Project Files

| File | Purpose |
|---|---|
| pdf_extractor.py | Extracts text page by page |
| text_chunker.py | Splits extracted text into chunks |
| document_processor.py | Combines extraction and chunking |
| main.py | FastAPI application and document APIs |
| test_document_pipeline.py | Tests the processing pipeline |
| docs/ | Sample PDF documents |
| uploads/ | Uploaded PDF documents |

## 3. Processing Pipeline

PDF document
    |
    v
pdf_extractor.py
    |
    v
Page-wise extracted text
    |
    v
text_chunker.py
    |
    v
Text chunks with page numbers
    |
    v
document_processor.py
    |
    v
Processed document chunks

## 4. Chunk Data Format

Each processed chunk is returned as a Python dictionary:

{
    "document_name": "example.pdf",
    "chunk_id": 1,
    "page_number": 1,
    "text": "Extracted document text..."
}

## 5. Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API homepage |
| GET | /health | Health check |
| POST | /upload | Upload and process a PDF |
| GET | /documents | List uploaded PDFs |
| GET | /documents/{filename} | Get document information |
| DELETE | /documents/{filename} | Delete an uploaded PDF |

## 6. Run the Backend

Activate the virtual environment:

.\venv\Scripts\Activate.ps1

Start the server:

uvicorn main:app --reload

Open API documentation:

http://127.0.0.1:8000/docs

## 7. Run Processing Tests

python pdf_extractor.py

python text_chunker.py

python document_processor.py

python test_document_pipeline.py

## 8. Integration Notes for Other Members

The document processing module can be imported using:

from document_processor import process_document

Example:

chunks = process_document("docs/example.pdf")

The returned chunks contain:
- document_name
- chunk_id
- page_number
- text

The embedding and vector database modules can use the text field as input while retaining the remaining fields as metadata.

## 9. Important Notes

- Only PDF files are currently supported.
- Page numbers are preserved for document references.
- The current chunking configuration uses 1000 characters with 200 characters of overlap.
- The current upload API returns processed chunks directly.
- Uploaded documents are stored in the backend/uploads directory.
- This module handles document processing, not legal advice or legal verification.

## 10. Member Responsibility

Member 1 - PDF Processing and Document Management
Project: LawLens
