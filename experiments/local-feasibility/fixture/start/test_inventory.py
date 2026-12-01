from inventory import summarize


def test_empty_inventory_has_no_rows():
    assert summarize([]) == []


def test_single_movement_preserves_sku_and_quantity():
    assert summarize([("Ax-1", 4)]) == [("Ax-1", 4)]
