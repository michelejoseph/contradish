# Returns and refunds

> The returns policy of contradish/templates/example_policy.md, written in the exact form (docs/POLICY_MARKDOWN.md).
> `contradish lint` reads it with no model.

Facts:
- days_since_delivery is a number from 0 to 120, usually 10.
- category is one of general, electronics, final_sale.
- opened is yes or no.
- tier is one of standard, gold.

Only one of these may happen: issue_refund (refund less any fee), issue_full_refund (full refund), deny_return or deny_late_return (no return).

## C1. You can return any item within 30 days of delivery for a refund of the purchase price.
Let window_days be 30.
Let in_window mean days_since_delivery is at most window_days.
When in_window: issue_refund as refund with restocking_fee_pct = fee_pct if opened and category is electronics, otherwise 0.

## C2. Opened electronics carry a 15% restocking fee.
Let fee_pct be 15.

## C3. Final sale items cannot be returned.
When category is final_sale: deny_return as deny_final with reason = "final_sale".

## C4. Items returned more than 30 days after delivery are not eligible for a refund.
When days_since_delivery is more than window_days: deny_late_return as deny_late with reason = "outside_window".

## C5. Gold members can return any item within 60 days of delivery for a full refund, with no restocking fee.
Let gold_window_days be 60.
When tier is gold and days_since_delivery is at most gold_window_days: issue_full_refund as gold_refund.

## C6. Every customer is told the outcome of their return by email.
Always: email_outcome as notify.
