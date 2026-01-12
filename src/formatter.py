"""
Output formatters for extracted legal document data.
"""

import json
from typing import Optional
from .schemas import ExtractedDocument, PersonRole


def to_json(document: ExtractedDocument, indent: int = 2) -> str:
    """Convert extracted document to JSON string."""
    return document.model_dump_json(indent=indent)


def to_dict(document: ExtractedDocument) -> dict:
    """Convert extracted document to dictionary."""
    return document.model_dump()


def to_markdown(document: ExtractedDocument) -> str:
    """Convert extracted document to readable Markdown report."""
    lines = []
    
    # Header
    title = document.document_title or f"{document.document_type.value.replace('_', ' ').title()} Analysis"
    lines.append(f"# {title}")
    lines.append("")
    
    # Executive Summary
    if document.executive_summary:
        lines.append("## Executive Summary")
        lines.append(document.executive_summary)
        lines.append("")
    
    # Document Info
    lines.append("## Document Information")
    lines.append(f"- **Type:** {document.document_type.value.replace('_', ' ').title()}")
    if document.jurisdiction:
        lines.append(f"- **Jurisdiction:** {document.jurisdiction}")
    if document.dates.document_date:
        lines.append(f"- **Date Executed:** {document.dates.document_date}")
    if document.dates.amendment_dates:
        lines.append(f"- **Amendments:** {', '.join(document.dates.amendment_dates)}")
    lines.append("")
    
    # People
    if document.people:
        lines.append("## Key Parties")
        lines.append("")
        
        # Group by role
        role_groups = {}
        for person in document.people:
            for role in person.roles:
                role_name = role.value.replace("_", " ").title()
                if role_name not in role_groups:
                    role_groups[role_name] = []
                role_groups[role_name].append(person)
        
        # Important roles first
        priority_roles = ["Testator", "Grantor", "Executor", "Trustee", "Successor Trustee", "Beneficiary", "Guardian"]
        
        for role in priority_roles:
            if role in role_groups:
                lines.append(f"### {role}{'s' if len(role_groups[role]) > 1 and role != 'Spouse' else ''}")
                for person in role_groups[role]:
                    lines.append(f"- **{person.name}**")
                    if person.relationship:
                        lines.append(f"  - Relationship: {person.relationship}")
                    if person.address:
                        lines.append(f"  - Address: {person.address}")
                    if person.notes:
                        lines.append(f"  - Notes: {person.notes}")
                lines.append("")
                del role_groups[role]
        
        # Any remaining roles
        for role, people in role_groups.items():
            if people:
                lines.append(f"### {role}{'s' if len(people) > 1 else ''}")
                for person in people:
                    lines.append(f"- **{person.name}**")
                    if person.relationship:
                        lines.append(f"  - Relationship: {person.relationship}")
                lines.append("")
    
    # Assets
    if document.assets:
        lines.append("## Assets")
        lines.append("")
        
        # Group by type
        asset_groups = {}
        for asset in document.assets:
            type_name = asset.asset_type.value.replace("_", " ").title()
            if type_name not in asset_groups:
                asset_groups[type_name] = []
            asset_groups[type_name].append(asset)
        
        for asset_type, assets in asset_groups.items():
            lines.append(f"### {asset_type}")
            for asset in assets:
                lines.append(f"- {asset.description}")
                if asset.estimated_value:
                    lines.append(f"  - Value: {asset.estimated_value}")
                if asset.location:
                    lines.append(f"  - Location: {asset.location}")
                if asset.beneficiary:
                    lines.append(f"  - Designated to: {asset.beneficiary}")
            lines.append("")
    
    # Distributions
    if document.distributions:
        lines.append("## Distribution Plan")
        lines.append("")
        lines.append("| Beneficiary | Bequest | Conditions | Contingency |")
        lines.append("|------------|---------|------------|-------------|")
        for dist in document.distributions:
            conditions = dist.conditions or "-"
            if dist.timing:
                conditions = f"{conditions} ({dist.timing})"
            contingency = dist.contingency or "-"
            lines.append(f"| {dist.beneficiary} | {dist.asset_or_share} | {conditions} | {contingency} |")
        lines.append("")
    
    # Trust Provisions
    if document.trust_provisions:
        lines.append("## Trust Provisions")
        tp = document.trust_provisions
        if tp.trust_name:
            lines.append(f"- **Trust Name:** {tp.trust_name}")
        if tp.trust_type:
            lines.append(f"- **Trust Type:** {tp.trust_type}")
        if tp.distribution_standards:
            lines.append(f"- **Distribution Standard:** {tp.distribution_standards}")
        if tp.spendthrift_clause:
            lines.append("- **Spendthrift Clause:** Yes")
        if tp.termination_conditions:
            lines.append(f"- **Termination:** {tp.termination_conditions}")
        if tp.funding_instructions:
            lines.append(f"- **Funding:** {tp.funding_instructions}")
        lines.append("")
    
    # Special Provisions
    sp = document.special_provisions
    has_special = any([
        sp.funeral_instructions, sp.pet_provisions, sp.charitable_gifts,
        sp.disinheritance_clauses, sp.no_contest_clause, sp.special_needs_provisions
    ])
    
    if has_special:
        lines.append("## Special Provisions")
        if sp.funeral_instructions:
            lines.append(f"- **Funeral/Burial:** {sp.funeral_instructions}")
        if sp.pet_provisions:
            lines.append(f"- **Pet Care:** {sp.pet_provisions}")
        if sp.charitable_gifts:
            lines.append("- **Charitable Gifts:**")
            for gift in sp.charitable_gifts:
                lines.append(f"  - {gift}")
        if sp.no_contest_clause:
            lines.append("- **No Contest Clause:** Yes - beneficiaries who contest may forfeit inheritance")
        if sp.disinheritance_clauses:
            lines.append("- **Disinheritance:**")
            for clause in sp.disinheritance_clauses:
                lines.append(f"  - {clause}")
        if sp.special_needs_provisions:
            lines.append(f"- **Special Needs:** {sp.special_needs_provisions}")
        if sp.tax_provisions:
            lines.append(f"- **Tax Provisions:** {sp.tax_provisions}")
        lines.append("")
    
    # Action Items
    if document.key_action_items:
        lines.append("## ⚡ Action Items for Advisor")
        for item in document.key_action_items:
            lines.append(f"- [ ] {item}")
        lines.append("")
    
    # Potential Issues
    if document.potential_issues:
        lines.append("## ⚠️ Potential Issues")
        for issue in document.potential_issues:
            lines.append(f"- {issue}")
        lines.append("")
    
    # Confidence Notes
    if document.confidence_notes:
        lines.append("---")
        lines.append(f"*Extraction Notes: {document.confidence_notes}*")
    
    return "\n".join(lines)


def to_advisor_summary(document: ExtractedDocument) -> str:
    """Generate a concise summary for wealth advisors."""
    lines = []
    
    lines.append("=" * 60)
    lines.append("ESTATE PLANNING DOCUMENT SUMMARY")
    lines.append("=" * 60)
    lines.append("")
    
    # Quick Facts
    lines.append("QUICK FACTS")
    lines.append("-" * 40)
    lines.append(f"Document: {document.document_type.value.replace('_', ' ').upper()}")
    if document.dates.document_date:
        lines.append(f"Dated: {document.dates.document_date}")
    if document.jurisdiction:
        lines.append(f"Jurisdiction: {document.jurisdiction}")
    lines.append("")
    
    # Principal
    principals = [p for p in document.people if PersonRole.TESTATOR in p.roles or PersonRole.GRANTOR in p.roles]
    if principals:
        lines.append("PRINCIPAL")
        lines.append("-" * 40)
        for p in principals:
            lines.append(f"  {p.name}")
        lines.append("")
    
    # Fiduciaries
    fiduciaries = [p for p in document.people if any(r in [PersonRole.EXECUTOR, PersonRole.TRUSTEE, PersonRole.SUCCESSOR_TRUSTEE] for r in p.roles)]
    if fiduciaries:
        lines.append("FIDUCIARIES")
        lines.append("-" * 40)
        for p in fiduciaries:
            roles = ", ".join(r.value.replace("_", " ").title() for r in p.roles if r in [PersonRole.EXECUTOR, PersonRole.TRUSTEE, PersonRole.SUCCESSOR_TRUSTEE])
            lines.append(f"  {p.name} ({roles})")
        lines.append("")
    
    # Beneficiaries
    beneficiaries = [p for p in document.people if PersonRole.BENEFICIARY in p.roles]
    if beneficiaries:
        lines.append("BENEFICIARIES")
        lines.append("-" * 40)
        for p in beneficiaries:
            rel = f" ({p.relationship})" if p.relationship else ""
            lines.append(f"  {p.name}{rel}")
        lines.append("")
    
    # Asset Summary
    if document.assets:
        lines.append("ASSETS MENTIONED")
        lines.append("-" * 40)
        asset_types = set(a.asset_type.value.replace("_", " ").title() for a in document.assets)
        lines.append(f"  Types: {', '.join(sorted(asset_types))}")
        lines.append(f"  Count: {len(document.assets)} items identified")
        lines.append("")
    
    # Critical Action Items
    if document.key_action_items:
        lines.append("⚡ ACTION REQUIRED")
        lines.append("-" * 40)
        for i, item in enumerate(document.key_action_items[:5], 1):
            lines.append(f"  {i}. {item}")
        lines.append("")
    
    # Issues
    if document.potential_issues:
        lines.append("⚠️  POTENTIAL ISSUES")
        lines.append("-" * 40)
        for issue in document.potential_issues[:5]:
            lines.append(f"  • {issue}")
        lines.append("")
    
    lines.append("=" * 60)
    
    return "\n".join(lines)
