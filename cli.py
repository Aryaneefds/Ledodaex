#!/usr/bin/env python3
"""
Legal Document Data Extractor CLI

Extract structured data from wills, trusts, and estate planning documents
using AI-powered analysis.
"""

import os
import sys
import json
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.parser import DocumentParser, ParsedDocument
from src.extractor import LegalDocumentExtractor, ExtractionResult
from src.formatter import to_json, to_markdown, to_advisor_summary


def print_banner():
    """Print welcome banner."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║       LEGAL DOCUMENT DATA EXTRACTOR                          ║
║       AI-Powered Estate Planning Document Analysis           ║
╚══════════════════════════════════════════════════════════════╝
    """)


def extract_document(
    file_path: str,
    provider: str = "openai",
    model: str = None,
    output_format: str = "markdown",
    output_file: str = None,
    verbose: bool = False
) -> bool:
    """
    Extract data from a legal document.
    
    Returns True on success, False on failure.
    """
    
    # Check file exists
    if not os.path.exists(file_path):
        print(f"❌ Error: File not found: {file_path}")
        return False
    
    # Parse document
    print(f"📄 Parsing document: {file_path}")
    parser = DocumentParser()
    
    try:
        parsed = parser.parse(file_path)
        print(f"   ✓ Parsed {parsed.word_count} words from {parsed.page_count} page(s)")
    except Exception as e:
        print(f"❌ Error parsing document: {e}")
        return False
    
    if verbose:
        print(f"   Preview: {parsed.text[:200]}...")
    
    # Extract with AI
    print(f"🤖 Extracting data using {provider} ({model or 'default model'})...")
    
    try:
        extractor = LegalDocumentExtractor(provider=provider, model=model)
        result = extractor.extract(parsed)
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        return False
    
    if not result.success:
        print(f"❌ Extraction failed: {result.error}")
        if verbose and result.raw_response:
            print(f"   Raw response: {result.raw_response[:500]}...")
        return False
    
    print(f"   ✓ Extraction complete ({result.tokens_used or 'unknown'} tokens)")
    
    # Format output
    doc = result.document
    
    if output_format == "json":
        output = to_json(doc)
    elif output_format == "summary":
        output = to_advisor_summary(doc)
    else:  # markdown
        output = to_markdown(doc)
    
    # Output result
    if output_file:
        with open(output_file, 'w') as f:
            f.write(output)
        print(f"💾 Saved to: {output_file}")
    else:
        print("\n" + "=" * 60)
        print(output)
    
    return True


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Extract structured data from legal documents using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py samples/sample_will.txt
  python cli.py document.pdf --format json --output result.json
  python cli.py trust.docx --provider anthropic --format summary
        """
    )
    
    parser.add_argument(
        "file",
        help="Path to the legal document (PDF, DOCX, or TXT)"
    )
    
    parser.add_argument(
        "--provider", "-p",
        choices=["openai", "anthropic"],
        default="openai",
        help="LLM provider (default: openai)"
    )
    
    parser.add_argument(
        "--model", "-m",
        help="Model name (default: provider's best model)"
    )
    
    parser.add_argument(
        "--format", "-f",
        choices=["markdown", "json", "summary"],
        default="markdown",
        help="Output format (default: markdown)"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output file path (prints to stdout if not specified)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Skip the welcome banner"
    )
    
    args = parser.parse_args()
    
    if not args.no_banner:
        print_banner()
    
    success = extract_document(
        file_path=args.file,
        provider=args.provider,
        model=args.model,
        output_format=args.format,
        output_file=args.output,
        verbose=args.verbose
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
