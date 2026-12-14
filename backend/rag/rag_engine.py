from backend.retrieval import retrieve_relevant_chunks


def prepare_rag_input(
    query: str,
    top_k: int = 5,
    document_id: str = None
) -> dict:
    """
    Retrieve relevant chunks, optionally restricted to one document,
    and prepare context and source references.
    """

    retrieved_chunks = retrieve_relevant_chunks(
        query=query,
        top_k=top_k,
        document_id=document_id
    )

    context_parts = []
    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        text = chunk.get("text", "")
        metadata = dict(chunk.get("metadata") or {})

        chunk_id = chunk.get("chunk_id") or metadata.get("chunk_id")

        source = metadata.copy()

        page_number = metadata.get("page_number", metadata.get("page"))
        if page_number is not None:
            source["page_number"] = page_number

        if chunk_id is not None:
            source["chunk_id"] = chunk_id

        if "distance" in chunk:
            source["distance"] = chunk["distance"]

        sources.append(source)

        if text and text.strip():
            source_label = f"[Source {index}]"

            filename = metadata.get("filename")
            page = metadata.get("page_number", metadata.get("page"))
            source_document_id = metadata.get("document_id")

            if filename:
                source_label += f" File: {filename}"

            if page is not None:
                source_label += f" | Page: {page}"

            if source_document_id:
                source_label += f" | Document ID: {source_document_id}"

            if chunk_id:
                source_label += f" | Chunk ID: {chunk_id}"

            context_parts.append(
                f"{source_label}\n{text.strip()}"
            )

    context = "\n\n".join(context_parts)

    return {
        "question": query,
        "context": context,
        "sources": sources
    }
