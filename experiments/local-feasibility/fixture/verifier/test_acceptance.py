from inventory import summarize


def test_groups_movements_and_keeps_first_appearance_after_interim_zero():
    movements = [("Z", 5), ("A", 3), ("Z", -5), ("B", 2), ("Z", 4)]
    assert summarize(movements) == [("Z", 4), ("A", 3), ("B", 2)]


def test_omits_zero_nets_but_keeps_negative_totals():
    movements = [("Z", 0), ("A", 2), ("B", -1), ("A", -2), ("B", -3)]
    assert summarize(movements) == [("B", -4)]


def test_keeps_case_and_whitespace_distinct():
    assert summarize([("ax", 1), ("AX", 2), ("ax ", 3), ("ax", 4)]) == [
        ("ax", 5),
        ("AX", 2),
        ("ax ", 3),
    ]


def test_result_is_fresh_and_input_unchanged():
    movements = [("A", 1), ("A", 2)]
    original = movements[:]
    result = summarize(movements=movements)
    second_result = summarize(movements=movements)
    assert result is not movements
    assert result is not second_result
    assert movements == original
    result.clear()
    assert second_result == [("A", 3)]
