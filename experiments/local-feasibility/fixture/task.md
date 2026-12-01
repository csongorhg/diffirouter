# Summarize inventory movements

Update `summarize(movements)` in `inventory.py` to return the net quantity per
SKU. Sum signed quantities for each SKU and omit SKUs whose net quantity is
zero. Preserve negative net quantities. Order the remaining rows by when the
SKU first appeared, even if its running quantity was zero along the way.
Treat SKUs as exact, case-sensitive strings. Leave the input list unchanged and
return a fresh list. Keep the existing function signature.
