


from backend.retrieval import retrieve_relevant_chunks


def prepare_rag_input(query: str, top_k: int = 5) -> dict:
    """
    Retrieve relevant document chunks and prepare structured
    context and source references for the backend.

    Args:
        query: Original user question.
        top_k: Maximum number of chunks to retrieve.

    Returns:
        Dictionary containing:
        - question: Original user question.
        - context: Combined retrieved document text.
        - sources: Source metadata for each retrieved chunk.
    """

    # Step 1: Retrieve relevant chunks using Member 2's function
    retrieved_chunks = retrieve_relevant_chunks(
        query=query,
        top_k=top_k
    )

    context_parts = []
    sources = []

    # Step 2: Process each retrieved chunk
    for index, chunk in enumerate(retrieved_chunks, start=1):

        text = chunk.get("text", "")

        # Preserve the original metadata
        metadata = dict(chunk.get("metadata") or {})

        # Get chunk ID wherever available
        chunk_id = chunk.get("chunk_id") or metadata.get("chunk_id")

        # Prepare source information
        source = metadata.copy()

        # Support both original 'page' and normalized 'page_number'
        page_number = metadata.get("page_number", metadata.get("page"))
        if page_number is not None:
            source["page_number"] = page_number

        if chunk_id is not None:
            source["chunk_id"] = chunk_id

        # Preserve retrieval distance if available
        if "distance" in chunk:
            source["distance"] = chunk["distance"]

        sources.append(source)

        # Step 3: Build a readable context section
        if text and text.strip():

            source_label = f"[Source {index}]"

            filename = metadata.get("filename")
            page = metadata.get("page_number", metadata.get("page"))
            document_id = metadata.get("document_id")

            if filename:
                source_label += f" File: {filename}"

            if page is not None:
                source_label += f" | Page: {page}"

            if document_id:
                source_label += f" | Document ID: {document_id}"

            if chunk_id:
                source_label += f" | Chunk ID: {chunk_id}"

            context_parts.append(
                f"{source_label}\n{text.strip()}"
            )

    # Step 4: Combine all retrieved chunks
    context = "\n\n".join(context_parts)

    # Step 5: Return structured RAG input for Member 4
    return {
        "question": query,
        "context": context,
        "sources": sources
    }
