import uuid
import re
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class DocumentChunk:
    id: str
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    chunk_index: int = 0


class DocumentProcessor:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text: str, metadata: Dict = None) -> List[DocumentChunk]:
        if not text:
            return []
        chunks = []
        start = 0
        text_len = len(text)
        index = 0

        while start < text_len:
            end = min(start + self.chunk_size, text_len)
            if end < text_len:
                last_period = text.rfind(".", start, end)
                last_newline = text.rfind("\n", start, end)
                split_at = max(last_period, last_newline)
                if split_at > start + self.chunk_size // 2:
                    end = split_at + 1

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk_meta = dict(metadata or {})
                chunks.append(DocumentChunk(
                    id=str(uuid.uuid4()),
                    text=chunk_text,
                    metadata=chunk_meta,
                    chunk_index=index,
                ))
                index += 1

            start = end - self.chunk_overlap if end < text_len else text_len

        return chunks

    def chunk_by_sentences(self, text: str, sentences_per_chunk: int = 5, metadata: Dict = None) -> List[DocumentChunk]:
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        chunks = []

        for i in range(0, len(sentences), sentences_per_chunk):
            chunk_sentences = sentences[i:i + sentences_per_chunk]
            chunk_text = " ".join(chunk_sentences)
            chunk_meta = dict(metadata or {})
            chunks.append(DocumentChunk(
                id=str(uuid.uuid4()),
                text=chunk_text,
                metadata=chunk_meta,
                chunk_index=i // sentences_per_chunk,
            ))

        return chunks

    def chunk_by_sections(self, text: str, metadata: Dict = None) -> List[DocumentChunk]:
        section_patterns = [
            r'(?i)(?:^|\n)(?:#+\s*|SUMMARY|EXPERIENCE|EDUCATION|SKILLS|PROJECTS|CERTIFICATIONS|PUBLICATIONS|AWARDS|LANGUAGES|REFERENCES|PROFILE|OBJECTIVE)',
        ]
        sections = re.split(section_patterns[0], text)
        sections = [s.strip() for s in sections if s.strip()]
        chunks = []

        for i, section in enumerate(sections):
            if len(section) > self.chunk_size:
                sub_chunks = self.chunk_text(section, metadata)
                chunks.extend(sub_chunks)
            else:
                chunk_meta = dict(metadata or {})
                chunks.append(DocumentChunk(
                    id=str(uuid.uuid4()),
                    text=section,
                    metadata=chunk_meta,
                    chunk_index=i,
                ))

        return chunks

    def extract_metadata_from_text(self, text: str) -> Dict[str, Any]:
        meta = {}
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text)
        if email_match:
            meta["email"] = email_match.group(0)

        url_match = re.search(r'(https?://[^\s]+)', text)
        if url_match:
            meta["url"] = url_match.group(0)

        year_match = re.findall(r'(19|20)\d{2}', text)
        if year_match:
            meta["years_mentioned"] = list(set(year_match))

        word_count = len(text.split())
        meta["word_count"] = word_count

        return meta


document_processor = DocumentProcessor()
