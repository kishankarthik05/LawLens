
from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path):
    """
    Extract text from a PDF while preserving page numbers.
    """

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("The provided file is not a PDF.")

    reader = PdfReader(str(pdf_path))
    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        extracted_pages.append({
            "page_number": page_number,
            "text": text.strip()
        })

    return extracted_pages


if __name__ == "__main__":
    docs_folder = Path(__file__).parent / "docs"

    for pdf_file in docs_folder.glob("*.pdf"):
        print(f"\nProcessing: {pdf_file.name}")

        pages = extract_text_from_pdf(pdf_file)

        print(f"Total pages: {len(pages)}")

        for page in pages:
            print(f"\n--- Page {page['page_number']} ---")
            print(page["text"][:500])
