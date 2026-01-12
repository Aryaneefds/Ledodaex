#!/usr/bin/env python3
"""
Demo script showing the extraction output format.
Runs without an API key using pre-defined extracted data.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.schemas import (
    ExtractedDocument, DocumentType, PersonRole, AssetType,
    Person, Asset, Distribution, TrustProvisions, KeyDates, SpecialProvisions
)
from src.formatter import to_markdown, to_advisor_summary, to_json


def create_sample_extraction():
    """Create a realistic extraction result for demonstration."""
    return ExtractedDocument(
        document_type=DocumentType.WILL,
        document_title="Last Will and Testament of Robert James Harrison",
        jurisdiction="New York",
        dates=KeyDates(
            document_date="March 14, 2023",
            amendment_dates=[]
        ),
        people=[
            Person(
                name="Robert James Harrison",
                roles=[PersonRole.TESTATOR],
                address="1842 Oak Valley Drive, Westchester, NY"
            ),
            Person(
                name="Margaret Anne Harrison",
                roles=[PersonRole.SPOUSE, PersonRole.BENEFICIARY, PersonRole.EXECUTOR],
                relationship="Wife"
            ),
            Person(
                name="David Michael Harrison",
                roles=[PersonRole.BENEFICIARY, PersonRole.EXECUTOR],
                relationship="Son",
                notes="Born March 15, 1985. Successor executor."
            ),
            Person(
                name="Elizabeth Rose Harrison-Chen",
                roles=[PersonRole.BENEFICIARY],
                relationship="Daughter",
                notes="Born July 22, 1988"
            ),
            Person(
                name="James Robert Harrison",
                roles=[PersonRole.BENEFICIARY],
                relationship="Son",
                notes="Born December 3, 1992"
            ),
            Person(
                name="Patricia Harrison-Wells",
                roles=[PersonRole.GUARDIAN],
                relationship="Sister",
                notes="Guardian for minor children if wife predeceases"
            ),
            Person(
                name="Maria Santos",
                roles=[PersonRole.OTHER],
                relationship="Housekeeper",
                notes="20 years of service, receives $10,000 bequest"
            ),
        ],
        assets=[
            Asset(
                description="1967 Ford Mustang automobile",
                asset_type=AssetType.VEHICLE,
                beneficiary="David Michael Harrison"
            ),
            Asset(
                description="Collection of first edition books",
                asset_type=AssetType.PERSONAL_PROPERTY,
                beneficiary="Elizabeth Rose Harrison-Chen"
            ),
            Asset(
                description="Rolex Submariner watch (father's)",
                asset_type=AssetType.PERSONAL_PROPERTY,
                beneficiary="James Robert Harrison"
            ),
            Asset(
                description="Photography equipment and cameras",
                asset_type=AssetType.PERSONAL_PROPERTY,
                beneficiary="Michael Chen (grandson)",
                notes="To be received at age 18"
            ),
            Asset(
                description="Vacation property",
                asset_type=AssetType.REAL_ESTATE,
                location="445 Lakeview Road, Lake George, NY",
                beneficiary="Margaret Anne Harrison (primary), children (contingent)"
            ),
            Asset(
                description="Residuary Estate",
                asset_type=AssetType.RESIDUARY_ESTATE,
                notes="All remaining assets after specific bequests"
            ),
        ],
        distributions=[
            Distribution(
                beneficiary="Margaret Anne Harrison",
                asset_or_share="Entire residuary estate (if surviving)",
                contingency="If wife predeceases, split equally among three children"
            ),
            Distribution(
                beneficiary="David Michael Harrison",
                asset_or_share="1967 Ford Mustang + 1/3 residuary (if wife predeceases)"
            ),
            Distribution(
                beneficiary="Elizabeth Rose Harrison-Chen",
                asset_or_share="First edition books + 1/3 residuary (if wife predeceases)"
            ),
            Distribution(
                beneficiary="James Robert Harrison",
                asset_or_share="Rolex watch + 1/3 residuary (if wife predeceases)"
            ),
            Distribution(
                beneficiary="Westchester Community Foundation",
                asset_or_share="$50,000",
                conditions="For scholarship program"
            ),
            Distribution(
                beneficiary="St. Mary's Hospital",
                asset_or_share="$25,000"
            ),
            Distribution(
                beneficiary="Maria Santos",
                asset_or_share="$10,000",
                conditions="In appreciation of service"
            ),
        ],
        trust_provisions=None,
        special_provisions=SpecialProvisions(
            funeral_instructions="Cremation requested. Ashes to be scattered at Lake George, NY",
            pet_provisions="$5,000 to whoever cares for Max (Golden Retriever). Elizabeth preferred.",
            charitable_gifts=[
                "$50,000 to Westchester Community Foundation (scholarship)",
                "$25,000 to St. Mary's Hospital"
            ],
            no_contest_clause=True,
            tax_provisions="All taxes paid from residuary estate, not apportioned"
        ),
        executive_summary="""
Last Will and Testament of Robert James Harrison (Westchester, NY), executed March 14, 2023.
Primary beneficiary is wife Margaret Anne Harrison who receives the entire residuary estate.
If wife predeceases, estate splits equally among three children (David, Elizabeth, James).
Includes specific bequests of personal property, charitable gifts totaling $75,000, 
and provisions for minor beneficiaries (trust until age 25). Contains a no-contest clause.
""".strip(),
        key_action_items=[
            "Verify beneficiary designations on retirement accounts align with will provisions",
            "Confirm vacation property title matches trust/will provisions",
            "Review age 25 trust threshold - consider if appropriate for grandchildren",
            "Ensure digital asset access information in safe is current",
            "Discuss pet care plan with Elizabeth Harrison-Chen"
        ],
        potential_issues=[
            "Document is from 2023 - recommend annual review",
            "No explicit provision for incapacity/healthcare decisions - recommend healthcare proxy",
            "Digital assets section references password manager but no detailed instructions",
            "Guardian designation only covers minors - no provisions for special needs adult",
            "No specific investment direction for assets held in trust for minors"
        ],
        confidence_notes="High confidence extraction. All major sections clearly identified. Some relationship details inferred from context."
    )


def main():
    print("=" * 70)
    print("LEGAL DOCUMENT EXTRACTOR - DEMO OUTPUT")
    print("=" * 70)
    print("\nThis demonstrates the extraction output format using sample data.")
    print("In production, this data would be extracted by AI from your documents.\n")
    
    # Create sample data
    doc = create_sample_extraction()
    
    # Show advisor summary
    print("\n" + "=" * 70)
    print("ADVISOR SUMMARY FORMAT")
    print("=" * 70)
    print(to_advisor_summary(doc))
    
    # Show markdown
    print("\n" + "=" * 70)
    print("MARKDOWN REPORT FORMAT")
    print("=" * 70)
    print(to_markdown(doc))
    
    print("\n" + "=" * 70)
    print("To extract from your own documents, set your API key:")
    print("  export OPENAI_API_KEY='sk-...'")
    print("  python main.py path/to/your/document.pdf")
    print("=" * 70)


if __name__ == "__main__":
    main()
