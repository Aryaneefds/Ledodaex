"""
Data schemas for legal document extraction.
Defines structured types for estate planning entities.
"""

from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class DocumentType(str, Enum):
    """Types of legal documents we can process."""
    WILL = "will"
    TRUST = "trust"
    POWER_OF_ATTORNEY = "power_of_attorney"
    BENEFICIARY_DESIGNATION = "beneficiary_designation"
    ESTATE_PLAN = "estate_plan"
    UNKNOWN = "unknown"


class PersonRole(str, Enum):
    """Roles a person can have in estate planning documents."""
    TESTATOR = "testator"  # Person making the will
    GRANTOR = "grantor"  # Person creating a trust
    BENEFICIARY = "beneficiary"
    EXECUTOR = "executor"
    TRUSTEE = "trustee"
    SUCCESSOR_TRUSTEE = "successor_trustee"
    GUARDIAN = "guardian"
    WITNESS = "witness"
    NOTARY = "notary"
    POWER_OF_ATTORNEY_AGENT = "power_of_attorney_agent"
    SPOUSE = "spouse"
    CHILD = "child"
    OTHER = "other"


class AssetType(str, Enum):
    """Types of assets commonly found in estate documents."""
    REAL_ESTATE = "real_estate"
    BANK_ACCOUNT = "bank_account"
    INVESTMENT_ACCOUNT = "investment_account"
    RETIREMENT_ACCOUNT = "retirement_account"
    LIFE_INSURANCE = "life_insurance"
    BUSINESS_INTEREST = "business_interest"
    VEHICLE = "vehicle"
    PERSONAL_PROPERTY = "personal_property"
    JEWELRY = "jewelry"
    ART_COLLECTIBLES = "art_collectibles"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    DIGITAL_ASSETS = "digital_assets"
    CASH = "cash"
    RESIDUARY_ESTATE = "residuary_estate"
    OTHER = "other"


class Person(BaseModel):
    """A person mentioned in the legal document."""
    name: str = Field(description="Full name of the person")
    roles: List[PersonRole] = Field(default_factory=list, description="Roles this person plays")
    relationship: Optional[str] = Field(None, description="Relationship to testator/grantor")
    address: Optional[str] = Field(None, description="Address if mentioned")
    contact_info: Optional[str] = Field(None, description="Phone/email if mentioned")
    notes: Optional[str] = Field(None, description="Additional relevant information")


class Asset(BaseModel):
    """An asset mentioned in the document."""
    description: str = Field(description="Description of the asset")
    asset_type: AssetType = Field(description="Category of asset")
    estimated_value: Optional[str] = Field(None, description="Value if mentioned")
    location: Optional[str] = Field(None, description="Location/address of asset")
    account_info: Optional[str] = Field(None, description="Account numbers if applicable (partially redacted)")
    beneficiary: Optional[str] = Field(None, description="Designated beneficiary for this specific asset")
    notes: Optional[str] = Field(None, description="Additional details")


class Distribution(BaseModel):
    """A distribution instruction from the document."""
    beneficiary: str = Field(description="Who receives this distribution")
    asset_or_share: str = Field(description="What they receive (specific asset or percentage)")
    conditions: Optional[str] = Field(None, description="Any conditions on the distribution")
    timing: Optional[str] = Field(None, description="When distribution occurs (e.g., at age 25)")
    contingency: Optional[str] = Field(None, description="Alternate plan if primary beneficiary cannot receive")


class TrustProvisions(BaseModel):
    """Specific provisions for trust documents."""
    trust_name: Optional[str] = Field(None, description="Name of the trust")
    trust_type: Optional[str] = Field(None, description="Type of trust (revocable, irrevocable, etc.)")
    funding_instructions: Optional[str] = Field(None, description="How the trust is to be funded")
    distribution_standards: Optional[str] = Field(None, description="Standards for distributions (HEMS, etc.)")
    termination_conditions: Optional[str] = Field(None, description="When/how the trust terminates")
    spendthrift_clause: bool = Field(False, description="Whether spendthrift provisions exist")
    amendment_provisions: Optional[str] = Field(None, description="How trust can be amended")


class KeyDates(BaseModel):
    """Important dates from the document."""
    document_date: Optional[str] = Field(None, description="Date document was signed")
    effective_date: Optional[str] = Field(None, description="When document takes effect")
    amendment_dates: List[str] = Field(default_factory=list, description="Dates of any amendments")
    review_date: Optional[str] = Field(None, description="Scheduled review date if mentioned")


class SpecialProvisions(BaseModel):
    """Special provisions and instructions."""
    funeral_instructions: Optional[str] = Field(None, description="Burial/funeral preferences")
    pet_provisions: Optional[str] = Field(None, description="Care instructions for pets")
    charitable_gifts: List[str] = Field(default_factory=list, description="Charitable bequests")
    disinheritance_clauses: List[str] = Field(default_factory=list, description="Anyone specifically disinherited")
    no_contest_clause: bool = Field(False, description="Whether no-contest clause exists")
    special_needs_provisions: Optional[str] = Field(None, description="Special needs trust provisions")
    tax_provisions: Optional[str] = Field(None, description="Tax planning provisions")


class ExtractedDocument(BaseModel):
    """Complete extracted data from a legal document."""
    
    # Document metadata
    document_type: DocumentType = Field(description="Type of legal document")
    document_title: Optional[str] = Field(None, description="Title of the document")
    jurisdiction: Optional[str] = Field(None, description="State/jurisdiction")
    
    # Key dates
    dates: KeyDates = Field(default_factory=KeyDates, description="Important dates")
    
    # People involved
    people: List[Person] = Field(default_factory=list, description="All people mentioned")
    
    # Assets
    assets: List[Asset] = Field(default_factory=list, description="Assets mentioned")
    
    # Distributions
    distributions: List[Distribution] = Field(default_factory=list, description="Distribution instructions")
    
    # Trust-specific (if applicable)
    trust_provisions: Optional[TrustProvisions] = Field(None, description="Trust-specific provisions")
    
    # Special provisions
    special_provisions: SpecialProvisions = Field(default_factory=SpecialProvisions, description="Special instructions")
    
    # Summary
    executive_summary: Optional[str] = Field(None, description="Brief summary of the document")
    key_action_items: List[str] = Field(default_factory=list, description="Action items for advisor")
    potential_issues: List[str] = Field(default_factory=list, description="Potential issues or concerns identified")
    
    # Raw extraction confidence
    confidence_notes: Optional[str] = Field(None, description="Notes on extraction confidence")
