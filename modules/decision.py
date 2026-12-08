
def weighted_comparison(option_a, option_b, weights):

    if not weights:
        raise ValueError("Add at least one criterion.")

    total_weight = sum(weights.values())

    if total_weight <= 0:
        raise ValueError("Total weight must be positive.")

    if any(
        not 1 <= value <= 10
        for value in list(option_a.values()) + list(option_b.values())
    ):
        raise ValueError("Ratings must be between 1 and 10.")

    score_a = sum(
        option_a.get(key, 0) * weight
        for key, weight in weights.items()
    ) / total_weight

    score_b = sum(
        option_b.get(key, 0) * weight
        for key, weight in weights.items()
    ) / total_weight

    if score_a > score_b:
        winner = "Option A"
    elif score_b > score_a:
        winner = "Option B"
    else:
        winner = "Tie"

    return {
        "score_a": round(score_a, 2),
        "score_b": round(score_b, 2),
        "winner": winner
    }
