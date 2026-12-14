
def chunk_pages(pages, chunk_size=1000, overlap=200):
    """
    Divide extracted PDF text into smaller chunks.

    Each chunk retains its original page number.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")

    chunks = []
    step = chunk_size - overlap

    for page in pages:
        text = page["text"]
        page_number = page["page_number"]

        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page_number": page_number
                })

            start += step

    return chunks


if __name__ == "__main__":
    from pathlib import Path
    from backend.pdf_extractor import extract_text_from_pdf

    docs_folder = Path(__file__).parent / "docs"

    for pdf_file in docs_folder.glob("*.pdf"):
        print(f"\nProcessing: {pdf_file.name}")

        pages = extract_text_from_pdf(pdf_file)
        chunks = chunk_pages(pages)

        print(f"Pages extracted: {len(pages)}")
        print(f"Chunks created: {len(chunks)}")

        for index, chunk in enumerate(chunks[:3], start=1):
            print(f"\nChunk {index} | Page {chunk['page_number']}")
            print(chunk["text"][:200])
