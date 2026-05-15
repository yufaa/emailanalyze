from app.engine.routing import assign_region


def test_mazowieckie_centralny():
    assert assign_region("mazowieckie") == "Centralny"


def test_slaskie_poludniowy():
    assert assign_region("śląskie") == "Południowy"


def test_pomorskie_polnocny():
    assert assign_region("pomorskie") == "Północny"


def test_none_returns_none():
    assert assign_region(None) is None


def test_unknown_returns_none():
    assert assign_region("nieznane") is None


def test_case_insensitive():
    assert assign_region("MAZOWIECKIE") == "Centralny"
