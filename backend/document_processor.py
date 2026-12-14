from pathlib import Path
import hashlib

from backend.pdf_extractor import extract_text_from_pdf
from backend.text_chunker import chunk_pages
from backend.vector_database.chroma_store import store_document_chunks


def process_document(pdf_path):
    """
    Extract text from a PDF, divide it into chunks,
    and store the chunks in ChromaDB.
    Each chunk retains its page number and document name.
    """

    pdf_path = Path(pdf_path)

    pages = extract_text_from_pdf(pdf_path)
    chunks = chunk_pages(pages)

    processed_chunks = []

    document_id = hashlib.sha256(pdf_path.read_bytes()).hexdigest()

    for index, chunk in enumerate(chunks, start=1):
        processed_chunks.append({
            "document_name": pdf_path.name,
            "chunk_id": index,
            "page_number": chunk["page_number"],
            "text": chunk["text"]
        })

    texts = [chunk["text"] for chunk in processed_chunks]

    metadatas = [
        {
            "page_number": chunk["page_number"],
            "filename": chunk["document_name"],
            "document_id": document_id
        }
        for chunk in processed_chunks
    ]

    ids = [
        f"{document_id}_{chunk['chunk_id']}"
        for chunk in processed_chunks
    ]

    if texts:
        store_document_chunks(
            chunks=texts,
            metadatas=metadatas,
            ids=ids
        )

    return {
        "document_id": document_id,
        "chunks": processed_chunks
    }


if __name__ == "__main__":
    docs_folder = Path(__file__).parent / "docs"

    for pdf_file in docs_folder.glob("*.pdf"):
        print(f"\nProcessing: {pdf_file.name}")

        result = process_document(pdf_file)
        chunks = result["chunks"]

        print(f"Document ID: {result['document_id']}")
        print(f"Total chunks: {len(chunks)}")

        for chunk in chunks[:2]:
            print("\n------------------------------")
            print(f"Chunk ID: {chunk['chunk_id']}")
            print(f"Page: {chunk['page_number']}")
            print(f"Document: {chunk['document_name']}")
            print(f"Text: {chunk['text'][:200]}")
