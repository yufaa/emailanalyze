INVESTMENT_WEIGHTS: dict[str, int] = {
    "przemysłowa": 100,
    "infrastrukturalna": 90,
    "handlowa": 70,
    "biurowa": 60,
    "mieszkaniowa": 50,
    "magazynowa": 80,
    "hotelowa": 40,
    "rekreacyjna": 30,
}


def compute_priority(analysis: dict) -> str:
    inv_type = (analysis.get("investment_type") or "").lower().strip()
    score = INVESTMENT_WEIGHTS.get(inv_type, 10)

    if score >= 80:
        return "HIGH"
    elif score >= 50:
        return "MEDIUM"
    return "LOW"
