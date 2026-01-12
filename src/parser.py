"""
Document parser for legal documents.
Supports PDF, DOCX, and TXT files.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class ParsedDocument:
    """Result of parsing a document."""
    text: str
    filename: str
    file_type: str
    page_count: int
    word_count: int
    
    def __str__(self) -> str:
        return f"ParsedDocument({self.filename}, {self.word_count} words, {self.page_count} pages)"


class DocumentParser:
    """Parse legal documents from various file formats."""
    
    SUPPORTED_FORMATS = {'.pdf', '.docx', '.doc', '.txt', '.md'}
    
    def __init__(self):
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Check if required parsing libraries are available."""
        self.has_pypdf = False
        self.has_pdfplumber = False
        self.has_docx = False
        
        try:
            import PyPDF2
            self.has_pypdf = True
        except ImportError:
            pass
        
        try:
            import pdfplumber
            self.has_pdfplumber = True
        except ImportError:
            pass
        
        try:
            import docx
            self.has_docx = True
        except ImportError:
            pass
    
    def parse(self, file_path: str) -> ParsedDocument:
        """
        Parse a document and extract its text content.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            ParsedDocument with extracted text and metadata
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        suffix = path.suffix.lower()
        
        if suffix not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {suffix}. Supported: {self.SUPPORTED_FORMATS}")
        
        if suffix == '.pdf':
            return self._parse_pdf(path)
        elif suffix in {'.docx', '.doc'}:
            return self._parse_docx(path)
        elif suffix in {'.txt', '.md'}:
            return self._parse_text(path)
        else:
            raise ValueError(f"Unsupported format: {suffix}")
    
    def _parse_pdf(self, path: Path) -> ParsedDocument:
        """Parse PDF using pdfplumber (preferred) or PyPDF2 (fallback)."""
        
        if self.has_pdfplumber:
            return self._parse_pdf_pdfplumber(path)
        elif self.has_pypdf:
            return self._parse_pdf_pypdf2(path)
        else:
            raise ImportError("No PDF parsing library available. Install pdfplumber or PyPDF2.")
    
    def _parse_pdf_pdfplumber(self, path: Path) -> ParsedDocument:
        """Parse PDF using pdfplumber (better text extraction)."""
        import pdfplumber
        
        text_parts = []
        page_count = 0
        
        with pdfplumber.open(path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        full_text = '\n\n'.join(text_parts)
        
        return ParsedDocument(
            text=full_text,
            filename=path.name,
            file_type='pdf',
            page_count=page_count,
            word_count=len(full_text.split())
        )
    
    def _parse_pdf_pypdf2(self, path: Path) -> ParsedDocument:
        """Parse PDF using PyPDF2 (fallback)."""
        import PyPDF2
        
        text_parts = []
        
        with open(path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            page_count = len(reader.pages)
            
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        full_text = '\n\n'.join(text_parts)
        
        return ParsedDocument(
            text=full_text,
            filename=path.name,
            file_type='pdf',
            page_count=page_count,
            word_count=len(full_text.split())
        )
    
    def _parse_docx(self, path: Path) -> ParsedDocument:
        """Parse DOCX file."""
        if not self.has_docx:
            raise ImportError("python-docx not available. Install with: pip install python-docx")
        
        import docx
        
        doc = docx.Document(path)
        
        text_parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)
        
        full_text = '\n\n'.join(text_parts)
        
        return ParsedDocument(
            text=full_text,
            filename=path.name,
            file_type='docx',
            page_count=1,  # DOCX doesn't have clear page boundaries
            word_count=len(full_text.split())
        )
    
    def _parse_text(self, path: Path) -> ParsedDocument:
        """Parse plain text file."""
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Estimate pages (roughly 500 words per page)
        word_count = len(text.split())
        page_count = max(1, word_count // 500)
        
        return ParsedDocument(
            text=text,
            filename=path.name,
            file_type='txt',
            page_count=page_count,
            word_count=word_count
        )
    
    def parse_text_directly(self, text: str, source_name: str = "direct_input") -> ParsedDocument:
        """Create a ParsedDocument from text directly (for testing or API input)."""
        word_count = len(text.split())
        
        return ParsedDocument(
            text=text,
            filename=source_name,
            file_type='text',
            page_count=max(1, word_count // 500),
            word_count=word_count
        )


# Convenience function
def parse_document(file_path: str) -> ParsedDocument:
    """Parse a document file and return its content."""
    parser = DocumentParser()
    return parser.parse(file_path)
