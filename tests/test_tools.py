import re

import pytest
from pydantic import ValidationError

from assistant.tools import ALL_TOOLS, calculate_bmi, calculate_growth, get_current_date, say_hello


def test_say_hello():
    assert say_hello.invoke({"name": "Ahmed"}) == "Hello, Ahmed!"


def test_growth_uses_percent_not_decimal():
    out = calculate_growth.invoke(
        {"initial_money": 1000, "monthly_percentage": 5, "months": 12})
    assert "$1,795.86" in out


def test_growth_allows_zero_and_negative_rate():
    assert "$1,000.00" in calculate_growth.invoke(
        {"initial_money": 1000, "monthly_percentage": 0, "months": 12}
    )
    assert "$" in calculate_growth.invoke(
        {"initial_money": 1000, "monthly_percentage": -2, "months": 6}
    )


@pytest.mark.parametrize(
    "weight,height,word",
    [(50, 1.8, "underweight"), (70, 1.75, "normal"),
     (80, 1.7, "overweight"), (90, 1.5, "obese")],
)
def test_bmi_categories(weight, height, word):
    assert word in calculate_bmi.invoke({"weight": weight, "height": height})


@pytest.mark.parametrize("weight,height", [(70, 0), (70, -1), (-5, 1.7)])
def test_bmi_rejects_invalid_input(weight, height):
    with pytest.raises(ValidationError):
        calculate_bmi.invoke({"weight": weight, "height": height})


def test_date_format():
    assert re.search(r"\d{4}-\d{2}-\d{2}", get_current_date.invoke({}))


def test_tool_names_are_unique():
    names = [t.name for t in ALL_TOOLS]
    assert len(names) == len(set(names))
