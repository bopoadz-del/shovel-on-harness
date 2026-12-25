Source: the-shovel app/knowledge/construction_kb.json entry procurement.change_management @6ffec2d8; construction procurement procedures (general)
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Change / Variation Management Flow

Entry procurement.change_management (workflow, construction.procurement).

Governs the change-management cycle from a Request for Modification through an internal Back-up Sheet (Cost / Quality / Schedule impact assessment) and a Variation Settlement Recommendation to the issuance of an Employer's Instruction. A Variation Settlement Recommendation cannot proceed without an attached internal Back-up Sheet whose cost, quality and schedule impacts have been assessed.

States:

- RFM_RAISED
- BACKUP_SHEET
- VSR
- EMPLOYER_INSTRUCTION

Required documents:

- RequestForModification
- BackUpSheet
- VariationSettlementRecommendation
- EmployersInstruction

Approval roles:

- Contract_Administrator
- Project_Director

Transitions:

| from | to | guard |
|---|---|---|
| RFM_RAISED | BACKUP_SHEET | True |
| BACKUP_SHEET | VSR | context.back_up_sheet_attached == True and context.cost_quality_schedule_assessed == True |
| VSR | EMPLOYER_INSTRUCTION | context.vsr_approved == True |

Applies to: construction.procurement. Region specific: False. Project specific: False.
