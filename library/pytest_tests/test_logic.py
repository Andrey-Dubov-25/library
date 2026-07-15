import pytest

from core.views import build_rebalance_plan, apply_rebalance_plan
from core import constants


@pytest.mark.django_db
def test_build_plan_generates_action(libraries, stocks, library_a, library_b):
    """Тестирование создание плана."""

    plan = build_rebalance_plan(stocks, libraries)

    assert len(plan) == 1
    action = plan[0]

    assert action['from_library'] == library_a
    assert action['to_library'] == library_b


@pytest.mark.django_db
def test_apply_plan_updates_database(
    libraries, stocks, stock_a, stock_b, library_a, library_b
):
    """Тестирование применение плана."""

    plan = build_rebalance_plan(stocks, libraries)
    assert len(plan) == 1

    old_qty_a = stock_a.quantity
    old_qty_b = stock_b.quantity
    old_fullness_a = library_a.fullness
    old_fullness_b = library_b.fullness

    apply_rebalance_plan(plan)

    stock_a.refresh_from_db()
    stock_b.refresh_from_db()
    library_a.refresh_from_db()
    library_b.refresh_from_db()

    expected_move = constants.MOVE_AMOUNT_MIN

    assert stock_a.quantity == old_qty_a - expected_move
    assert stock_b.quantity == old_qty_b + expected_move
    assert library_a.fullness == old_fullness_a - expected_move
    assert library_b.fullness == old_fullness_b + expected_move
