"""Document extraction, chunking, retrieval, and prompt helpers for NoteSphere AI."""
from io import BytesIO
from pathlib import Path
import re

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_file(filename: str, data: bytes):
    """Return a list of {'page': int, 'text': str} records."""
    suffix = Path(filename).suffix.lower()
    pages = []
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(data))
        for number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"page": number, "text": text})
    elif suffix == ".docx":
        doc = Document(BytesIO(data))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        if text.strip():
            pages.append({"page": 1, "text": text})
        for table in doc.tables:
            rows = [" | ".join(cell.text for cell in row.cells) for row in table.rows]
            table_text = "\n".join(rows)
            if table_text.strip():
                pages.append({"page": len(pages) + 1, "text": table_text})
    elif suffix in {".txt", ".md"}:
        text = data.decode("utf-8", errors="replace")
        if text.strip():
            pages.append({"page": 1, "text": text})
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
    return pages


def chunk_pages(pages, source, chunk_words=220, overlap_words=40):
    """Split extracted text into overlapping word chunks with source/page metadata."""
    chunks = []
    for item in pages:
        words = re.findall(r"\S+", item["text"])
        if not words:
            continue
        start = 0
        while start < len(words):
            end = min(start + chunk_words, len(words))
            chunks.append({
                "source": source,
                "page": item["page"],
                "text": " ".join(words[start:end]),
            })
            if end == len(words):
                break
            start = max(end - overlap_words, start + 1)
    return chunks


def retrieve_chunks(query, chunks, top_k=5):
    """Retrieve the most relevant chunks using TF-IDF and cosine similarity."""
    if not chunks:
        return []
    corpus = [chunk["text"] for chunk in chunks]
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform(corpus + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
        ranked = scores.argsort()[::-1][:min(top_k, len(chunks))]
        return [chunks[i] for i in ranked if scores[i] > 0]
    except ValueError:
        # Empty vocabulary or text with no indexable terms.
        return chunks[:min(top_k, len(chunks))]


def format_context(chunks):
    if not chunks:
        return "No matching excerpts were found."
    return "\n\n".join(
        f"[Source: {c['source']}, page {c['page']}]\n{c['text']}"
        for c in chunks
    )


def build_summary_prompt(context, focus=""):
    return (
        "Create a clear, accurate summary of the source excerpts. Include a short overview, "
        "main ideas, important terms, and key takeaways. Cite source filenames and page numbers "
        "where useful. Do not add facts absent from the excerpts.\n"
        f"Focus: {focus or 'the supplied material'}\n\nSOURCE EXCERPTS:\n{context}"
    )


def build_study_guide_prompt(context, focus=""):
    return (
        "Create a student-friendly study guide based only on these source excerpts. "
        "Use headings, concise explanations, key terms with definitions, and a final revision checklist. "
        "Cite source filenames and page numbers. Do not invent facts.\n"
        f"Focus: {focus or 'the supplied material'}\n\nSOURCE EXCERPTS:\n{context}"
    )


def build_quiz_prompt(context, focus=""):
    return (
        "Create 8 multiple-choice practice questions based only on the excerpts. "
        "Give four options (A-D), mark the correct answer after each question, and add a one-sentence explanation. "
        "Vary difficulty. Cite source filenames and page numbers where relevant. "
        "Do not invent facts.\n"
        f"Focus: {focus or 'the supplied material'}\n\nSOURCE EXCERPTS:\n{context}"
    )
