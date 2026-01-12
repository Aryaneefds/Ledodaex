#!/usr/bin/env python3
"""
Legal Document Data Extractor - Main Entry Point

Extract structured data from wills, trusts, and estate planning documents.

Usage:
    # As a script
    python main.py samples/sample_will.txt
    
    # As a library
    from main import extract_legal_document
    result = extract_legal_document("path/to/document.pdf")
"""

import os
import sys
import json
from pathlib import Path
from typing import Optional, Literal

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.parser import DocumentParser, ParsedDocument
from src.extractor import LegalDocumentExtractor, ExtractionResult
from src.schemas import ExtractedDocument
from src.formatter import to_json, to_markdown, to_advisor_summary, to_dict


def extract_legal_document(
    file_path: str,
    provider: Literal["openai", "anthropic"] = "openai",
    model: Optional[str] = None,
    api_key: Optional[str] = None
) -> ExtractedDocument:
    """
    Extract structured data from a legal document.
    
    Args:
        file_path: Path to the document file (PDF, DOCX, or TXT)
        provider: LLM provider ("openai" or "anthropic")
        model: Optional model override
        api_key: Optional API key (defaults to environment variable)
        
    Returns:
        ExtractedDocument with all extracted information
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If extraction fails
    """
    # Parse the document
    parser = DocumentParser()
    parsed = parser.parse(file_path)
    
    # Extract with AI
    extractor = LegalDocumentExtractor(
        provider=provider,
        model=model,
        api_key=api_key
    )
    result = extractor.extract(parsed)
    
    if not result.success:
        raise ValueError(f"Extraction failed: {result.error}")
    
    return result.document


def extract_from_text(
    text: str,
    provider: Literal["openai", "anthropic"] = "openai",
    model: Optional[str] = None,
    api_key: Optional[str] = None
) -> ExtractedDocument:
    """
    Extract structured data from document text directly.
    
    Args:
        text: The document text
        provider: LLM provider ("openai" or "anthropic")
        model: Optional model override
        api_key: Optional API key
        
    Returns:
        ExtractedDocument with all extracted information
    """
    parser = DocumentParser()
    parsed = parser.parse_text_directly(text)
    
    extractor = LegalDocumentExtractor(
        provider=provider,
        model=model,
        api_key=api_key
    )
    result = extractor.extract(parsed)
    
    if not result.success:
        raise ValueError(f"Extraction failed: {result.error}")
    
    return result.document


def main():
    """Run extraction on a sample document."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Legal Document Extractor")
    parser.add_argument("file", nargs="?", default="samples/sample_will.txt",
                       help="Path to document file")
    parser.add_argument("--provider", "-p", default="openai",
                       choices=["openai", "anthropic"])
    parser.add_argument("--model", "-m", help="Model override")
    parser.add_argument("--format", "-f", default="markdown",
                       choices=["markdown", "json", "summary"])
    parser.add_argument("--output", "-o", help="Output file")
    
    args = parser.parse_args()
    
    print(f"\n🔍 Legal Document Extractor")
    print(f"=" * 50)
    
    # Check file
    if not os.path.exists(args.file):
        print(f"❌ File not found: {args.file}")
        sys.exit(1)
    
    print(f"📄 Document: {args.file}")
    print(f"🤖 Provider: {args.provider}")
    
    try:
        # Extract
        doc = extract_legal_document(
            args.file,
            provider=args.provider,
            model=args.model
        )
        
        # Format output
        if args.format == "json":
            output = to_json(doc)
        elif args.format == "summary":
            output = to_advisor_summary(doc)
        else:
            output = to_markdown(doc)
        
        # Output
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"💾 Saved to: {args.output}")
        else:
            print("\n" + output)
            
        print(f"\n✅ Extraction complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
