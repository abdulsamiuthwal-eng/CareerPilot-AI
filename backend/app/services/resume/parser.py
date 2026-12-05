"""
Document parser for extracting content from PDF, DOCX, and TXT files.
"""

import re
from typing import Optional, Dict, List, Tuple
from pathlib import Path


class DocumentParser:
    def parse(self, content: bytes, filename: str) -> Dict:
        ext = Path(filename).suffix.lower()

        parsers = {
            ".pdf": self._parse_pdf,
            ".docx": self._parse_docx,
            ".txt": self._parse_txt,
        }

        parser = parsers.get(ext)
        if not parser:
            raise ValueError(f"Unsupported file format: {ext}")

        return parser(content)

    def _parse_pdf(self, content: bytes) -> Dict:
        try:
            import io
            from PyPDF2 import PdfReader

            reader = PdfReader(io.BytesIO(content))
            pages = []
            full_text = []

            for page in reader.pages:
                text = page.extract_text() or ""
                pages.append(text)
                full_text.append(text)

            return {
                "raw_text": "\n".join(full_text),
                "page_count": len(reader.pages),
                "word_count": sum(len(t.split()) for t in full_text),
            }
        except ImportError:
            return self._parse_txt(content)

    def _parse_docx(self, content: bytes) -> Dict:
        try:
            import io
            from docx import Document

            doc = Document(io.BytesIO(content))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            full_text = "\n".join(paragraphs)

            return {
                "raw_text": full_text,
                "page_count": len(doc.sections),
                "word_count": len(full_text.split()),
            }
        except ImportError:
            return self._parse_txt(content)

    def _parse_txt(self, content: bytes) -> Dict:
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("latin-1")

        return {
            "raw_text": text,
            "page_count": text.count("\n\n") + 1,
            "word_count": len(text.split()),
        }


class TextCleaner:
    @staticmethod
    def clean(text: str) -> str:
        text = TextCleaner._normalize_unicode(text)
        text = TextCleaner._remove_hidden_chars(text)
        text = TextCleaner._normalize_whitespace(text)
        text = TextCleaner._normalize_bullets(text)
        text = TextCleaner._normalize_line_breaks(text)
        text = TextCleaner._merge_broken_paragraphs(text)
        text = text.strip()
        return text

    @staticmethod
    def _normalize_unicode(text: str) -> str:
        import unicodedata
        return unicodedata.normalize("NFKC", text)

    @staticmethod
    def _remove_hidden_chars(text: str) -> str:
        return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    @staticmethod
    def _normalize_whitespace(text: str) -> str:
        text = re.sub(r"[ \t]+", " ", text)
        return text

    @staticmethod
    def _normalize_bullets(text: str) -> str:
        bullet_chars = "•●▪▸▹►‣⁃◦-–—*"
        pattern = f"[{re.escape(bullet_chars)}]"
        text = re.sub(pattern, "•", text)
        return text

    @staticmethod
    def _normalize_line_breaks(text: str) -> str:
        text = re.sub(r"\r\n", "\n", text)
        text = re.sub(r"\r", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text

    @staticmethod
    def _merge_broken_paragraphs(text: str) -> str:
        lines = text.split("\n")
        merged = []
        for line in lines:
            if merged and line and not line[0].isupper() and not line.startswith("•"):
                merged[-1] += " " + line
            else:
                merged.append(line)
        return "\n".join(merged)

    @staticmethod
    def normalize_email(text: str) -> str:
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        return re.sub(email_pattern, lambda m: m.group(0).lower(), text)

    @staticmethod
    def normalize_phone(text: str) -> str:
        phone_patterns = [
            (r"(\+1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", None),
            (r"\+\d{1,3}[-.\s]?\d{1,14}", None),
        ]
        for pattern, _ in phone_patterns:
            text = re.sub(pattern, lambda m: m.group(0).strip(), text)
        return text


class SectionDetector:
    SECTION_PATTERNS = {
        "profile": r"(?i)^(profile|about me|personal statement|professional summary|career objective|summary)\s*$",
        "experience": r"(?i)^(experience|work experience|professional experience|employment|work history|career history)\s*$",
        "education": r"(?i)^(education|academic background|qualifications|educational background)\s*$",
        "skills": r"(?i)^(skills|technical skills|core competencies|competencies|expertise|technologies)\s*$",
        "projects": r"(?i)^(projects|personal projects|academic projects|key projects|project experience)\s*$",
        "certifications": r"(?i)^(certifications|certificates|professional certifications|licenses|accreditations)\s*$",
        "languages": r"(?i)^(languages|languages spoken)\s*$",
        "publications": r"(?i)^(publications|research|research papers|papers)\s*$",
        "achievements": r"(?i)^(achievements|awards|honors|recognition|accomplishments)\s*$",
        "volunteer": r"(?i)^(volunteer|volunteer work|volunteering|community service)\s*$",
        "references": r"(?i)^(references|professional references)\s*$",
        "additional": r"(?i)^(additional|additional information|other|miscellaneous)\s*$",
    }

    @classmethod
    def detect_sections(cls, lines: List[str]) -> List[Dict]:
        sections = []
        current_section = None
        current_content = []

        for i, line in enumerate(lines):
            section_type = cls._match_section(line.strip())

            if section_type:
                if current_section:
                    sections.append({
                        "section_type": current_section,
                        "content": "\n".join(current_content).strip(),
                        "order": len(sections),
                    })
                current_section = section_type
                current_content = []
            elif current_section:
                current_content.append(line)

        if current_section:
            sections.append({
                "section_type": current_section,
                "content": "\n".join(current_content).strip(),
                "order": len(sections),
            })

        return sections

    @classmethod
    def _match_section(cls, line: str) -> Optional[str]:
        if not line or len(line) > 100:
            return None
        for section_type, pattern in cls.SECTION_PATTERNS.items():
            if re.match(pattern, line):
                return section_type
        return None
