# Requirements

> Status: draft v1. Items marked *(hypothesis)* will be validated against the real data in DE-002.

## Stakeholder and decision
**Stakeholder:** Deputy Director of Healthcare Management of a regional Health Service (Magallanes focus).
**Decision:** Where and when to reinforce ER staff (doctors, nurses, technicians) **before** the winter peak, instead of reacting during it.

## Business questions
1. Which facilities have the highest weekly ER demand, and how does it change through the year?
2. In which epidemiological weeks does the winter peak start, and how does this year compare with previous years?
3. How much of the ER demand is explained by respiratory causes, and in which age groups (especially children under 5 and adults 65+)?
4. Which facilities show the largest year-over-year increase in demand for the same weeks?

## Metrics
- **Total ER visits** (sum of visits) → Q1, Q2, Q4
- **Respiratory ER visits** → Q3
- **Respiratory share** = respiratory visits / total visits → Q3
- **Week-over-week change (%)** → Q1, Q2
- **Year-over-year change (%)** for the same week → Q2, Q4

## Dimensions
- **Facility:** code, name, type (hospital, SAR, SAPU, SUR), commune, region *(type and location via the DEIS facilities catalog)*
- **Time:** year, epidemiological week
- **Cause:** total, respiratory (and its subtypes), other groups *(hypothesis)*
- **Age group:** e.g. <1, 1–4, 5–14, 15–64, 65+ *(hypothesis)*

## Grain
*(hypothesis)* One row = number of ER visits **for one facility, in one epidemiological week, for one cause, for one age group**.
The source is already aggregated, so our grain cannot be finer than that.

## Freshness
**Weekly.** Staffing decisions take weeks to execute, so daily data would not change the decision. The pipeline must also handle **revisions**: the source may update recent weeks after first publication.

## Out of scope
- Patient-level analysis (the data is aggregated and de-identified).
- Capacity data: staff, beds, supplies, costs (not available in this source).
- Waiting times or quality of care.
- Machine learning forecasting (possible future phase).

## Privacy considerations
The source is public, aggregated and de-identified. The project will not attempt to re-identify individuals, and very small counts will not be used to draw conclusions about specific people.
