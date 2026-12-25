Source: the-shovel app/knowledge/construction_kb.json entry procurement.interim_payment_flow @6ffec2d8; construction procurement procedures (general)
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Interim Payment Certification Flow

Entry procurement.interim_payment_flow (workflow, construction.procurement).

Governs the progress / interim payment cycle from a registered contractor payment request through cost-consultant recommendation and a mandatory payment-certificate checklist review to the issuance of a Payment Advice. A Payment Advice cannot be issued unless the payment-certificate checklist has passed.

States:

- PAYMENT_REQUEST
- PAYMENT_CERT_RECOMMENDATION
- CHECKLIST_REVIEW
- PAYMENT_ADVICE_ISSUED

Required documents:

- PaymentCertRecommendation
- PaymentCertificateChecklist
- PaymentAdviceLetter

Approval roles:

- Cost_Consultant
- Contract_Administrator

Transitions:

| from | to | guard |
|---|---|---|
| PAYMENT_REQUEST | PAYMENT_CERT_RECOMMENDATION | context.payment_request_registered == True |
| PAYMENT_CERT_RECOMMENDATION | CHECKLIST_REVIEW | True |
| CHECKLIST_REVIEW | PAYMENT_ADVICE_ISSUED | context.payment_certificate_checklist_passed == True |

Applies to: construction.procurement. Region specific: False. Project specific: False.
