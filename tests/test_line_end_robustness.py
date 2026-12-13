from math import log

import pytest

from voynichlab.line_end_robustness import end_contrast, matched_ends


def test_identical_distributions_with_different_sample_sizes():
    result = end_contrast({"a": 1, "b": 2}, {"a": 2, "b": 4})
    assert result is not None
    assert result.pooled_entropy_nats > 0
    assert result.jsd_nats == pytest.approx(0.0)
    assert result.normalized == pytest.approx(0.0)


def test_disjoint_point_masses_use_equal_position_weights():
    result = end_contrast({"a": 1}, {"b": 99})
    assert result is not None
    assert result.jsd_nats == pytest.approx(log(2))
    assert result.normalized == pytest.approx(1.0)


def test_missing_class_and_zero_entropy_are_distinct():
    assert end_contrast({}, {"a": 4}) is None
    result = end_contrast({"a": 2}, {"a": 4})
    assert result is not None
    assert result.jsd_nats == 0
    assert result.normalized is None


def test_invariant_to_glyph_renaming_and_position_swap():
    a, b = {"a": 3, "b": 1}, {"a": 2, "c": 2}
    expected = end_contrast(a, b)
    actual = end_contrast({"z": 2, "x": 2}, {"z": 3, "y": 1})
    assert expected is not None and actual is not None
    assert actual.jsd_nats == pytest.approx(expected.jsd_nats)
    assert actual.normalized == pytest.approx(expected.normalized)


def test_original_positions_and_code_points_are_preserved():
    result = matched_ends([
        ["unused", "ab", "c\u0301"],
        ["a", None, "good"],
        ["a", "good", ""],
        ["solo"],
        [],
    ])
    assert result.eligible == 1
    assert result.too_short == 2
    assert result.invalid_end == 2
    assert result.last == {"\u0301": 1}
    assert result.penultimate == {"b": 1}


@pytest.mark.parametrize("bad", [{"a": -1}, {"a": True}, {"abc": 1}])
def test_bad_count_tables_fail_closed(bad):
    with pytest.raises(ValueError):
        end_contrast(bad, {"a": 1})
