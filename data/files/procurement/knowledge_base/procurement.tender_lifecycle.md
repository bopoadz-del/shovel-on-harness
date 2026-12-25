Source: the-shovel app/knowledge/construction_kb.json entry procurement.tender_lifecycle @6ffec2d8; construction procurement procedures (general)
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Construction tender lifecycle

Entry procurement.tender_lifecycle (workflow, construction.procurement).

Job Requisition -> Sole Source justification (optional) -> Request for Authority to Tender (RAT) -> RFP issue -> Tender queries -> Tender Analysis (RAP) -> Preferred Tenderer -> BAFO -> Award.

States:

- JOB_REQUISITION
- SOLE_SOURCE_REVIEW
- RAT_REQUESTED
- RAT_ISSUED
- RFP_ISSUED
- TENDER_QUERIES
- TENDER_ANALYSIS
- PREFERRED_TENDERER
- BAFO
- AWARDED

Required documents:

- JobRequisition
- SoleSourceJustification
- RAT
- RFP
- TenderEvaluationReport
- AwardRecommendationLetter

Approval roles:

- Estimator
- Project_Management_Lead
- Contracts_Manager
- Tender_Analysis_Committee
- Project_Director

Transitions:

| from | to | guard |
|---|---|---|
| JOB_REQUISITION | SOLE_SOURCE_REVIEW | context.sole_source == True |
| JOB_REQUISITION | RAT_REQUESTED | context.sole_source != True |
| SOLE_SOURCE_REVIEW | RAT_REQUESTED | context.sole_source_signed_by_estimator and context.sole_source_signed_by_vp_pm and context.sole_source_signed_by_contracts_mgr |
| RAT_REQUESTED | RAT_ISSUED | context.rat_authority_approved == True |
| RAT_ISSUED | RFP_ISSUED | context.rat_number is not None |
| RFP_ISSUED | TENDER_QUERIES | True |
| TENDER_QUERIES | TENDER_ANALYSIS | context.tender_queries_closed == True |
| TENDER_ANALYSIS | PREFERRED_TENDERER | context.evaluation_report_signed |
| PREFERRED_TENDERER | BAFO | True |
| BAFO | AWARDED | context.award_recommendation_letter_issued |

Applies to: construction.procurement. Region specific: False. Project specific: False.
Standards: job_requisition, request_for_proposals, tender_analysis, contract_award
