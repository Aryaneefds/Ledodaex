"""
AI-powered extraction agent for legal documents.
Uses LLM to extract structured data from document text.
"""

import os
import json
from typing import Optional, Literal
from dataclasses import dataclass

from .schemas import (
    ExtractedDocument, DocumentType, PersonRole, AssetType,
    Person, Asset, Distribution, TrustProvisions, KeyDates,
    SpecialProvisions
)
from .parser import ParsedDocument


# Extraction prompt template
EXTRACTION_PROMPT = """You are a legal document analysis expert specializing in estate planning documents. Your task is to carefully analyze the provided document and extract structured information.

**Document Type Identification:**
First, identify what type of document this is:
- Will (Last Will and Testament)
- Trust (Revocable/Irrevocable Trust)
- Power of Attorney
- Beneficiary Designation
- Estate Plan (comprehensive)
- Unknown

**Extract the following information:**

1. **PEOPLE** - Identify all individuals mentioned with their roles:
   - Testator/Grantor (person creating the document)
   - Beneficiaries (who receives assets)
   - Executors (who administers the estate)
   - Trustees (who manages trust assets)
   - Guardians (for minor children)
   - Witnesses and Notary
   - Family relationships

2. **ASSETS** - List all assets mentioned:
   - Real estate (properties, addresses)
   - Financial accounts (banks, investments, retirement)
   - Life insurance policies
   - Business interests
   - Personal property (vehicles, jewelry, art)
   - Digital assets

3. **DISTRIBUTIONS** - How assets are distributed:
   - Who gets what
   - Percentages or specific bequests
   - Conditions (age requirements, etc.)
   - Contingencies (if beneficiary predeceases)

4. **TRUST PROVISIONS** (if applicable):
   - Trust name and type
   - Distribution standards
   - Termination conditions
   - Spendthrift clauses

5. **SPECIAL PROVISIONS**:
   - Funeral/burial instructions
   - Pet care provisions
   - Charitable gifts
   - Disinheritance clauses
   - No-contest clauses
   - Special needs provisions

6. **KEY DATES**:
   - Document execution date
   - Amendment dates
   - Effective dates

7. **ACTION ITEMS & ISSUES**:
   - What should a financial advisor follow up on?
   - Potential issues or concerns (outdated provisions, missing information, conflicts)

**Output Format:**
Respond with a valid JSON object matching the schema. Be thorough but only include information explicitly stated in the document. If information is not present, use null or empty arrays.

---

**DOCUMENT TEXT:**
{document_text}

---

**EXTRACTED DATA (JSON):**"""


@dataclass
class ExtractionResult:
    """Result of document extraction."""
    success: bool
    document: Optional[ExtractedDocument]
    raw_response: str
    error: Optional[str] = None
    tokens_used: Optional[int] = None


class LegalDocumentExtractor:
    """
    AI-powered extractor for legal documents.
    Supports OpenAI and Anthropic backends.
    """
    
    def __init__(
        self,
        provider: Literal["openai", "anthropic"] = "openai",
        model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize the extractor.
        
        Args:
            provider: LLM provider ("openai" or "anthropic")
            model: Model name (defaults to best available)
            api_key: API key (or set via environment variable)
        """
        self.provider = provider
        self.api_key = api_key
        
        if provider == "openai":
            self.model = model or "gpt-4o"
            self._init_openai()
        elif provider == "anthropic":
            self.model = model or "claude-sonnet-4-20250514"
            self._init_anthropic()
        else:
            raise ValueError(f"Unknown provider: {provider}")
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI not installed. Run: pip install openai")
        
        api_key = self.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY or pass api_key.")
        
        self.client = OpenAI(api_key=api_key)
    
    def _init_anthropic(self):
        """Initialize Anthropic client."""
        try:
            import anthropic
        except ImportError:
            raise ImportError("Anthropic not installed. Run: pip install anthropic")
        
        api_key = self.api_key or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("Anthropic API key required. Set ANTHROPIC_API_KEY or pass api_key.")
        
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def extract(self, document: ParsedDocument, max_tokens: int = 8000) -> ExtractionResult:
        """
        Extract structured data from a parsed document.
        
        Args:
            document: Parsed document to extract from
            max_tokens: Maximum tokens for the response
            
        Returns:
            ExtractionResult with extracted data or error
        """
        # Prepare the prompt
        prompt = EXTRACTION_PROMPT.format(document_text=document.text)
        
        # Truncate if too long (leave room for response)
        max_input_chars = 100000  # ~25k tokens for context
        if len(prompt) > max_input_chars:
            truncated_text = document.text[:max_input_chars - len(EXTRACTION_PROMPT) - 500]
            truncated_text += "\n\n[... DOCUMENT TRUNCATED DUE TO LENGTH ...]"
            prompt = EXTRACTION_PROMPT.format(document_text=truncated_text)
        
        try:
            if self.provider == "openai":
                return self._extract_openai(prompt, max_tokens)
            else:
                return self._extract_anthropic(prompt, max_tokens)
        except Exception as e:
            return ExtractionResult(
                success=False,
                document=None,
                raw_response="",
                error=str(e)
            )
    
    def _extract_openai(self, prompt: str, max_tokens: int) -> ExtractionResult:
        """Extract using OpenAI."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a legal document analysis expert. Extract information accurately and output valid JSON only."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.1,  # Low temperature for accuracy
            response_format={"type": "json_object"}
        )
        
        raw_response = response.choices[0].message.content
        tokens_used = response.usage.total_tokens if response.usage else None
        
        return self._parse_response(raw_response, tokens_used)
    
    def _extract_anthropic(self, prompt: str, max_tokens: int) -> ExtractionResult:
        """Extract using Anthropic Claude."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[
                {"role": "user", "content": prompt}
            ],
            system="You are a legal document analysis expert. Extract information accurately and output valid JSON only. Do not include any text before or after the JSON."
        )
        
        raw_response = response.content[0].text
        tokens_used = response.usage.input_tokens + response.usage.output_tokens if response.usage else None
        
        return self._parse_response(raw_response, tokens_used)
    
    def _parse_response(self, raw_response: str, tokens_used: Optional[int]) -> ExtractionResult:
        """Parse the LLM response into structured data."""
        try:
            # Try to extract JSON from response
            json_str = raw_response.strip()
            
            # Handle markdown code blocks
            if json_str.startswith("```"):
                lines = json_str.split("\n")
                json_lines = []
                in_json = False
                for line in lines:
                    if line.startswith("```") and not in_json:
                        in_json = True
                        continue
                    elif line.startswith("```") and in_json:
                        break
                    elif in_json:
                        json_lines.append(line)
                json_str = "\n".join(json_lines)
            
            # Parse JSON
            data = json.loads(json_str)
            
            # Convert to structured document
            document = self._dict_to_document(data)
            
            return ExtractionResult(
                success=True,
                document=document,
                raw_response=raw_response,
                tokens_used=tokens_used
            )
            
        except json.JSONDecodeError as e:
            return ExtractionResult(
                success=False,
                document=None,
                raw_response=raw_response,
                error=f"Failed to parse JSON response: {e}",
                tokens_used=tokens_used
            )
        except Exception as e:
            return ExtractionResult(
                success=False,
                document=None,
                raw_response=raw_response,
                error=f"Failed to process response: {e}",
                tokens_used=tokens_used
            )
    
    def _dict_to_document(self, data: dict) -> ExtractedDocument:
        """Convert parsed JSON dict to ExtractedDocument."""
        
        # Parse document type
        doc_type_str = data.get("document_type", "unknown").lower()
        try:
            doc_type = DocumentType(doc_type_str)
        except ValueError:
            doc_type = DocumentType.UNKNOWN
        
        # Parse people
        people = []
        for p in data.get("people", []):
            if isinstance(p, dict):
                roles = []
                for r in p.get("roles", []):
                    try:
                        roles.append(PersonRole(r.lower().replace(" ", "_")))
                    except ValueError:
                        roles.append(PersonRole.OTHER)
                
                people.append(Person(
                    name=p.get("name", "Unknown"),
                    roles=roles,
                    relationship=p.get("relationship"),
                    address=p.get("address"),
                    contact_info=p.get("contact_info"),
                    notes=p.get("notes")
                ))
        
        # Parse assets
        assets = []
        for a in data.get("assets", []):
            if isinstance(a, dict):
                try:
                    asset_type = AssetType(a.get("asset_type", "other").lower().replace(" ", "_"))
                except ValueError:
                    asset_type = AssetType.OTHER
                
                assets.append(Asset(
                    description=a.get("description", "Unknown asset"),
                    asset_type=asset_type,
                    estimated_value=a.get("estimated_value"),
                    location=a.get("location"),
                    account_info=a.get("account_info"),
                    beneficiary=a.get("beneficiary"),
                    notes=a.get("notes")
                ))
        
        # Parse distributions
        distributions = []
        for d in data.get("distributions", []):
            if isinstance(d, dict):
                distributions.append(Distribution(
                    beneficiary=d.get("beneficiary", "Unknown"),
                    asset_or_share=d.get("asset_or_share", "Unknown"),
                    conditions=d.get("conditions"),
                    timing=d.get("timing"),
                    contingency=d.get("contingency")
                ))
        
        # Parse key dates
        dates_data = data.get("dates", {}) or {}
        dates = KeyDates(
            document_date=dates_data.get("document_date"),
            effective_date=dates_data.get("effective_date"),
            amendment_dates=dates_data.get("amendment_dates", []),
            review_date=dates_data.get("review_date")
        )
        
        # Parse trust provisions
        trust_data = data.get("trust_provisions")
        trust_provisions = None
        if trust_data and isinstance(trust_data, dict):
            trust_provisions = TrustProvisions(
                trust_name=trust_data.get("trust_name"),
                trust_type=trust_data.get("trust_type"),
                funding_instructions=trust_data.get("funding_instructions"),
                distribution_standards=trust_data.get("distribution_standards"),
                termination_conditions=trust_data.get("termination_conditions"),
                spendthrift_clause=trust_data.get("spendthrift_clause", False),
                amendment_provisions=trust_data.get("amendment_provisions")
            )
        
        # Parse special provisions
        special_data = data.get("special_provisions", {}) or {}
        special_provisions = SpecialProvisions(
            funeral_instructions=special_data.get("funeral_instructions"),
            pet_provisions=special_data.get("pet_provisions"),
            charitable_gifts=special_data.get("charitable_gifts", []),
            disinheritance_clauses=special_data.get("disinheritance_clauses", []),
            no_contest_clause=special_data.get("no_contest_clause", False),
            special_needs_provisions=special_data.get("special_needs_provisions"),
            tax_provisions=special_data.get("tax_provisions")
        )
        
        return ExtractedDocument(
            document_type=doc_type,
            document_title=data.get("document_title"),
            jurisdiction=data.get("jurisdiction"),
            dates=dates,
            people=people,
            assets=assets,
            distributions=distributions,
            trust_provisions=trust_provisions,
            special_provisions=special_provisions,
            executive_summary=data.get("executive_summary"),
            key_action_items=data.get("key_action_items", []),
            potential_issues=data.get("potential_issues", []),
            confidence_notes=data.get("confidence_notes")
        )


def extract_from_file(
    file_path: str,
    provider: str = "openai",
    model: Optional[str] = None
) -> ExtractionResult:
    """
    Convenience function to extract data from a file.
    
    Args:
        file_path: Path to the document
        provider: LLM provider ("openai" or "anthropic")
        model: Model name (optional)
        
    Returns:
        ExtractionResult with extracted data
    """
    from .parser import parse_document
    
    # Parse the document
    parsed = parse_document(file_path)
    
    # Extract with AI
    extractor = LegalDocumentExtractor(provider=provider, model=model)
    return extractor.extract(parsed)
