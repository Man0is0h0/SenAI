# SenAI Solutions - Enterprise Pricing Policy and Billing Guidelines

## 1. Executive Summary & Purpose
This document establishes the official billing policies, plan structures, subscription limits, and discount frameworks for the SenAI CRM Intelligence Platform. Every billing interaction, auto-agent calculation, and manual customer support upgrade must adhere strictly to the protocols described herein. These rules exist to protect company margin, maintain pricing integrity, and ensure consistency across our global client base.

---

## 2. Standard Pricing Tier Structure

SenAI Solutions offers three primary commercial tiers tailored to different organizational scales.

| Plan Tier | Monthly Cost (Per Seat) | Annual Cost (Per Seat, Billed Annually) | Minimum Seats | Included API Credits (Per Month) | Base Features |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Free / Basic** | $0.00 | $0.00 | 1 | 100 | Basic Email Triage, Single Queue, 1-day retention |
| **Standard** | $49.00 | $39.00 | 5 | 10,000 | Advanced Categorization, RAG Access, 30-day history |
| **Pro** | $299.00 | $239.00 | 10 | 100,000 | Multi-agent pipelines, Web Intelligence, 1-year history |
| **Enterprise** | Custom Quote | Custom Quote | 50 | Unlimited | Custom vector databases, Dedicated SLAs, HIPAA/GDPR add-ons |

### Plan Details and Thresholds
- **Seat Overages**: If an account registers more active users than their plan's current allocation, the system automatically bills the card on file pro-rata for the remainder of the billing cycle.
- **Credit Refresh**: API and Web Intelligence credits refresh on the 1st of each calendar month at 00:00 UTC and do not roll over.

---

## 3. Non-Profit and Educational Discounts

SenAI Solutions is committed to supporting social impact and academic research. We offer specialized discount models for eligible entities.

### Policy Rules for Discounts
1. **Eligibility Criteria**: Non-profit discounts are strictly limited to registered 501(c)(3) organizations (in the US) or equivalent registered non-governmental organizations (NGOs) globally. Official tax exemption certificates must be uploaded to the billing portal for validation.
2. **Discount Percentage**: Approved non-profits receive a flat **30% discount** applied to either the Standard or Pro tier subscriptions.
3. **Enterprise Exclusion**: The non-profit discount does **not** apply to custom negotiated Enterprise contracts.
4. **Educational Pricing**: Registered academic institutions (universities, schools) qualify for a **50% discount** on Standard plans specifically for classroom or research use (subject to a maximum of 200 seats).

### Non-Profit Discount Calculation Example
If a 501(c)(3) organization purchases 10 Pro plan seats on a monthly billing cycle:
- **Base Cost**: 10 seats * $299.00 = $2,990.00 / month
- **Discount (30% off)**: $2,990.00 * 0.30 = $897.00
- **Final Billed Amount**: $2,990.00 - $897.00 = **$2,093.00 / month**

---

## 4. Pro-Rata Mid-Cycle Upgrade Rules

Clients frequently scale their operations mid-cycle. SenAI utilizes a strict pro-rata calculations model for plan changes, seat additions, and tier upgrades to ensure fairness.

### Mathematical Formula for Pro-Rata Upgrades
The pro-rata calculation is based on the exact number of days remaining in the current billing cycle:

$$\text{Charge} = \frac{\text{Remaining Days in Cycle}}{\text{Total Days in Cycle}} \times (\text{New Plan Rate} - \text{Old Plan Rate})$$

### Multi-Seat Addition Example
A client on the **Pro Plan** with 10 seats ($2,990.00/mo) wants to add **5 seats** ($1,495.00/mo) with exactly **12 days remaining** in their 30-day billing cycle:
- **Total Days in Billing Cycle**: 30 days
- **Remaining Days**: 12 days
- **Monthly Delta**: 5 seats * $299.00 = $1,495.00
- **Pro-Rata Charge**: $(12 / 30) \times \$1,495.00 = 0.4 \times \$1,495.00 = \$598.00$
- **Billing Outcome**: The client is charged **$598.00** immediately. On the next renewal date, the subscription updates to the full 15-seat rate ($4,485.00/mo).

---

## 5. Enterprise Custom Pricing & Negotiation Guidelines

Enterprise deals represent strategic accounts. Any deviation from the standard pricing framework must undergo formal approvals.

### Pricing Deviations Protocol
- **Sales Discretion**: Account executives can discount Standard or Pro plans by up to 10% for annual commitments without approval.
- **VP Finance Approval**: Discount requests between 11% and 25% require written approval from the VP of Finance.
- **Board Approval**: Any contract offering discounts greater than 25% or containing custom pricing models (e.g. usage-based vectors) must be approved by the executive board.

---

## 6. Frequently Asked Questions (FAQ)

### Q1: What happens if I upgrade from Standard to Pro mid-month?
Your card on file is billed immediately for the pro-rated cost difference for the remaining days of the current month. The old plan credit is automatically deducted from the Pro invoice.

### Q2: Do you offer bulk discounts on seats?
Yes. Accounts purchasing more than 50 seats on Standard or Pro plans are automatically routed to our Enterprise team to structure volume-based pricing discounts.

### Q3: Can a non-profit organization receive discounts on Enterprise tiers?
No. Non-profit discounts are limited strictly to self-service Standard and Pro tiers. Enterprise pricing is already highly customized.

---

## 7. Edge Cases and Conflict Resolution

### Late Payments
If a payment fails on the subscription renewal date:
- **Day 1-3**: System retry sequence initiates. Access remains active.
- **Day 4**: Grace period warning email sent.
- **Day 7**: Account is downgraded to restricted read-only mode.
- **Day 14**: Account suspension. All background AI ingestion tasks stop.

### Currency and Tax Variations
All rates listed are in USD ($). Local VAT, GST, and sales taxes are calculated at checkout based on the business billing address.
