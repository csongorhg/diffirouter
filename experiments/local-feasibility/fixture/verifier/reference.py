def summarize(movements: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Return nonzero net quantities in first-seen SKU order."""
    totals: dict[str, int] = {}
    for sku, quantity in movements:
        totals[sku] = totals.get(sku, 0) + quantity
    return [(sku, quantity) for sku, quantity in totals.items() if quantity != 0]
