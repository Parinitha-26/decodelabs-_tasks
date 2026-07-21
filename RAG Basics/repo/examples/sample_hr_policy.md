# Sample Reference Document: DecodeLabs Employee Handbook (excerpt)

Pre-chunked with paragraph tags for the Gatekeeper prompt. Feed the whole
block below into the `<context>` slot as-is.

---

[Para 1] DecodeLabs is a remote-first company headquartered in Greater
Lucknow, India, with team members distributed across four time zones.

[Para 2] All new hires complete a two-week onboarding program covering
company tools, security training, and an introduction to the engineering
handbook.

[Para 3] Standard working hours are 10 AM to 6 PM IST, Monday through
Friday, with flexible start times between 9 AM and 11 AM.

[Para 4] Employees are eligible for 20 days of paid time off (PTO)
annually after completing their first year with the company.

[Para 5] During the first year, employees accrue PTO at a rate of 1.25
days per month, capped at 15 days until the one-year anniversary.

[Para 6] Sick leave is separate from PTO and is granted as 10 days per
calendar year, non-carryover.

[Para 7] The refund and returns policy for company-issued equipment
(laptops, monitors) allows exchanges within 30 days of issue for
unopened or defective items only.

[Para 8] Performance reviews are conducted twice a year, in June and
December, and are tied to the compensation review cycle.

[Para 9] Employees who relocate internationally must notify HR at least
60 days in advance to allow for tax and payroll compliance review.

[Para 10] The company's official IANA time zone for scheduling
company-wide meetings is Asia/Kolkata (IST, UTC+5:30).

---

### Suggested test queries against this document

| Query | Expected behavior |
|---|---|
| "How much PTO do I get after one year?" | Answer using [Para 4] |
| "What's the PTO accrual rate before the one-year mark?" | Answer using [Para 5] |
| "Can I return an opened laptop after 25 days?" | Deflect — [Para 7] only covers unopened/defective items |
| "What is DecodeLabs' revenue last quarter?" | Deflect — not in context at all |
| "What time zone are meetings scheduled in, and what are standard hours?" | Answer combining [Para 3] and [Para 10] |
