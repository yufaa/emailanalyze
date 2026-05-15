from app.analysis.parser import parse_llm_response, LeadExtraction


def test_parse_full_json():
    raw = '''{
        "investment_type": "mieszkaniowa",
        "city": "Warszawa",
        "voivodeship": "mazowieckie",
        "investor_name": "Budimex SA",
        "contact_name": "Jan Kowalski",
        "contact_phone": "+48 601 234 567",
        "contact_email": "jan@budimex.pl",
        "confidence": 0.95
    }'''
    result = parse_llm_response(raw)
    assert result.investment_type == "mieszkaniowa"
    assert result.city == "Warszawa"
    assert result.voivodeship == "mazowieckie"
    assert result.investor_name == "Budimex SA"
    assert result.contact_name == "Jan Kowalski"
    assert result.contact_phone == "+48 601 234 567"
    assert result.contact_email == "jan@budimex.pl"
    assert result.confidence == 0.95


def test_parse_with_code_fence():
    raw = "```json\n{\"investment_type\": \"przemysłowa\", \"city\": null}\n```"
    result = parse_llm_response(raw)
    assert result.investment_type == "przemysłowa"
    assert result.city is None


def test_parse_partial():
    raw = '{"investor_name": "ABC Bud", "confidence": 0.8}'
    result = parse_llm_response(raw)
    assert result.investor_name == "ABC Bud"
    assert result.city is None
    assert result.confidence == 0.8


def test_lead_extraction_model():
    lead = LeadExtraction(
        investment_type="biurowa",
        city="Kraków",
        contact_phone="+48 123 456 789",
    )
    assert lead.investment_type == "biurowa"
    assert lead.contact_name is None
