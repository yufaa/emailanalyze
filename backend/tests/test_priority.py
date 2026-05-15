from app.engine.priority import compute_priority


def test_industrial_is_high():
    assert compute_priority({"investment_type": "przemysłowa"}) == "HIGH"


def test_infrastructure_is_high():
    assert compute_priority({"investment_type": "infrastrukturalna"}) == "HIGH"


def test_residential_is_medium():
    assert compute_priority({"investment_type": "mieszkaniowa"}) == "MEDIUM"


def test_commercial_is_medium():
    assert compute_priority({"investment_type": "handlowa"}) == "MEDIUM"


def test_unknown_is_low():
    assert compute_priority({"investment_type": "nieznana"}) == "LOW"


def test_empty_is_low():
    assert compute_priority({}) == "LOW"


def test_case_insensitive():
    assert compute_priority({"investment_type": "PRZEMYSŁOWA"}) == "HIGH"
