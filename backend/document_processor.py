from pathlib import Path
from pdf_extractor import extract_text_from_pdf
from text_chunker import chunk_pages


def process_document(pdf_path):
    """
    Extract text from a PDF and divide it into chunks.
    Each chunk retains its page number and document name.
    """

    pdf_path = Path(pdf_path)

    pages = extract_text_from_pdf(pdf_path)
    chunks = chunk_pages(pages)

    processed_chunks = []

    for index, chunk in enumerate(chunks, start=1):
        processed_chunks.append({
            "document_name": pdf_path.name,
            "chunk_id": index,
            "page_number": chunk["page_number"],
            "text": chunk["text"]
        })

    return processed_chunks


if __name__ == "__main__":
    docs_folder = Path(__file__).parent / "docs"

    for pdf_file in docs_folder.glob("*.pdf"):
        print(f"\nProcessing: {pdf_file.name}")

        chunks = process_document(pdf_file)

        print(f"Total chunks: {len(chunks)}")

        for chunk in chunks[:2]:
            print("\n------------------------------")
            print(f"Chunk ID: {chunk['chunk_id']}")
            print(f"Page: {chunk['page_number']}")
            print(f"Document: {chunk['document_name']}")
            print(f"Text: {chunk['text'][:200]}")
