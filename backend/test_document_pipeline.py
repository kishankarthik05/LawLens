from pathlib import Path
from document_processor import process_document


def main():
    docs_folder = Path(__file__).parent / "docs"
    pdf_files = list(docs_folder.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in the docs folder.")
        return

    print(f"Found {len(pdf_files)} PDF document(s).")

    for pdf_file in pdf_files:
        print("\n" + "=" * 60)
        print(f"DOCUMENT: {pdf_file.name}")

        chunks = process_document(pdf_file)

        print(f"Total chunks: {len(chunks)}")

        if chunks:
            print("\nFirst chunk preview:")
            print(f"Chunk ID: {chunks[0]['chunk_id']}")
            print(f"Page number: {chunks[0]['page_number']}")
            print(f"Text: {chunks[0]['text'][:300]}")

    print("\nPipeline test completed.")


if __name__ == "__main__":
    main()
