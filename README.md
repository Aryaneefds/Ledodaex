# Legal Document Data Extractor

**AI-powered extraction of structured data from wills, trusts, and estate planning documents.**

Built for financial advisors and wealth management firms who need to quickly extract key information from complex legal documents for estate planning purposes.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **📄 Multi-format Support**: PDF, DOCX, and TXT files
- **🤖 AI-Powered Extraction**: Uses GPT-4o or Claude to understand legal language
- **🌐 Web Interface**: Modern dark-theme UI with drag & drop upload
- **📊 Structured Output**: Pydantic models for type-safe data
- **👥 Entity Recognition**: Extracts people, roles, and relationships
- **💰 Asset Identification**: Real estate, accounts, insurance, business interests
- **📝 Distribution Mapping**: Who gets what, conditions, and contingencies
- **⚠️ Issue Detection**: Identifies potential problems and action items
- **📋 Multiple Output Formats**: Markdown reports, JSON, or advisor summaries

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Aryaneefds/Ledodaex.git
cd Ledodaex

# Install dependencies
pip install -r requirements.txt
```

### Set API Key

```bash
# For OpenAI (default)
export OPENAI_API_KEY="your-api-key"

# For Anthropic Claude
export ANTHROPIC_API_KEY="your-api-key"
```

### Option 1: Web Interface (Recommended)

```bash
# Start the web server
python server.py

# Open http://localhost:8000 in your browser
```

The web interface provides:
- 🎯 Drag & drop file upload
- ⏳ Real-time extraction progress
- 📑 Interactive results with tabs (Overview, People, Assets, Distributions, Actions)
- 💾 Export to JSON or Markdown
- 🎮 Demo mode (no API key required)

### Option 2: Command Line

```bash
# Basic extraction (outputs markdown)
python main.py path/to/will.pdf

# JSON output
python main.py document.pdf --format json --output result.json

# Use Claude instead of GPT-4
python main.py document.docx --provider anthropic

# Advisor summary format
python main.py trust.txt --format summary
```

### Option 3: Demo Mode

Try the extractor without an API key:

```bash
# Run demo with sample data
python demo.py
```

## Web API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web interface |
| `/api/upload` | POST | Upload document for extraction |
| `/api/jobs/{id}` | GET | Get extraction status/results |
| `/api/jobs/{id}/markdown` | GET | Get results as Markdown |
| `/api/jobs/{id}/summary` | GET | Get advisor summary |
| `/api/demo` | POST | Run demo extraction |
| `/api/health` | GET | Health check |

## Usage as a Library

```python
from main import extract_legal_document
from src.formatter import to_markdown, to_json, to_advisor_summary

# Extract from a file
doc = extract_legal_document("path/to/will.pdf")

# Access structured data
print(f"Document Type: {doc.document_type}")
print(f"Jurisdiction: {doc.jurisdiction}")

# List all beneficiaries
for person in doc.people:
    if "beneficiary" in [r.value for r in person.roles]:
        print(f"Beneficiary: {person.name} ({person.relationship})")

# Get assets
for asset in doc.assets:
    print(f"Asset: {asset.description} - {asset.asset_type.value}")

# Format as markdown report
report = to_markdown(doc)
print(report)

# Or get JSON
json_data = to_json(doc)
```

## What Gets Extracted

### 👤 People
- Testator/Grantor (document creator)
- Beneficiaries with relationships
- Executors and Trustees
- Guardians for minors
- Witnesses and Notary

### 💰 Assets
- Real estate with addresses
- Financial accounts (bank, investment, retirement)
- Life insurance policies
- Business interests
- Personal property (vehicles, jewelry, collectibles)
- Digital assets

### 📋 Distributions
- Who gets what
- Specific bequests vs. percentages
- Conditions (age requirements, etc.)
- Contingencies (if beneficiary predeceases)

### 📜 Trust Provisions
- Trust name and type (revocable, irrevocable)
- Distribution standards (HEMS, etc.)
- Spendthrift clauses
- Termination conditions

### ⚡ Advisor Action Items
- Follow-up tasks automatically identified
- Potential issues and concerns
- Outdated provisions needing review
- Missing information

## Project Structure

```
Ledodaex/
├── server.py            # FastAPI web server
├── main.py              # CLI entry point
├── cli.py               # Full CLI interface
├── demo.py              # Demo script
├── requirements.txt     # Dependencies
├── src/
│   ├── __init__.py
│   ├── parser.py        # Document parsing (PDF, DOCX, TXT)
│   ├── schemas.py       # Pydantic data models
│   ├── extractor.py     # AI extraction engine
│   └── formatter.py     # Output formatters
├── static/
│   └── index.html       # Web frontend
├── samples/             # Sample legal documents
│   ├── sample_will.txt
│   └── sample_trust.txt
└── output/              # Extraction results
```

## Supported Formats

| Type | Extensions | Library Used |
|------|------------|--------------|
| PDF | `.pdf` | pdfplumber, PyPDF2 |
| Word | `.docx`, `.doc` | python-docx |
| Text | `.txt`, `.md` | Built-in |

## LLM Providers

| Provider | Model | Environment Variable |
|----------|-------|---------------------|
| OpenAI | gpt-4o (default) | `OPENAI_API_KEY` |
| Anthropic | claude-sonnet-4-20250514 | `ANTHROPIC_API_KEY` |

## Example Output

```
============================================================
ESTATE PLANNING DOCUMENT SUMMARY
============================================================

QUICK FACTS
----------------------------------------
Document: WILL
Dated: March 14, 2023
Jurisdiction: New York

PRINCIPAL
----------------------------------------
  Robert James Harrison

FIDUCIARIES
----------------------------------------
  Margaret Anne Harrison (Executor)
  David Michael Harrison (Executor)

BENEFICIARIES
----------------------------------------
  Margaret Anne Harrison (Wife)
  David Michael Harrison (Son)
  Elizabeth Rose Harrison-Chen (Daughter)
  James Robert Harrison (Son)

ASSETS MENTIONED
----------------------------------------
  Types: Real Estate, Vehicle, Personal Property, Cash
  Count: 8 items identified

⚡ ACTION REQUIRED
----------------------------------------
  1. Verify current beneficiary designations on retirement accounts
  2. Confirm trust funding for minor grandchildren
  3. Review tax provisions for current estate tax laws

⚠️  POTENTIAL ISSUES
----------------------------------------
  • Document is from 2023 - recommend annual review
  • No provisions for digital asset management
  • Trust age thresholds may need adjustment

============================================================
```

## Security & Privacy

- 🔒 Documents are processed locally and via API
- 🗑️ No document content is stored after extraction
- 🔑 API keys should be secured via environment variables
- 📋 Extracted data should be handled according to your firm's data policies

## Requirements

- Python 3.8+
- OpenAI API key or Anthropic API key
- Dependencies listed in `requirements.txt`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Built for the financial advisory and wealth management industry to streamline estate planning document review.
