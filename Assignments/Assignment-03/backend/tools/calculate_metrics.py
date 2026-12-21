
"""
Tool 3: Engineering Metrics Calculator

Purpose:
    Perform deterministic engineering calculations.

Why a Python tool?
    LLMs can make arithmetic mistakes. By delegating calculations
    to Python, we get consistent and reproducible results.
"""


def calculate_metrics(
    metric: str,
    baseline: float,
    improved: float
) -> dict:
    """
    Calculate the percentage improvement or reduction.

    Args:
        metric: Name of the metric being measured.
        baseline: Original measurement.
        improved: New measurement.

    Returns:
        Dictionary containing the absolute and percentage change.
    """

    # STEP 1: Validate the inputs.
    if not metric or not metric.strip():
        return {"error": "Metric name cannot be empty."}

    if baseline <= 0:
        return {"error": "Baseline must be greater than zero."}

    if improved < 0:
        return {"error": "Improved value cannot be negative."}

    # STEP 2: Calculate the absolute difference.
    absolute_change = baseline - improved

    # STEP 3: Calculate percentage reduction.
    percentage_change = (absolute_change / baseline) * 100

    # STEP 4: Return structured results.
    return {
        "metric": metric,
        "baseline": baseline,
        "improved": improved,
        "absolute_change": round(absolute_change, 2),
        "percentage_change": round(percentage_change, 2)
    }
