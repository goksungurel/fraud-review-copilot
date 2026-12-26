"""citation_guard LLM'e sormadan, deterministik calistigi icin agsiz test edilebilir."""
from app.agents.nodes.citation_guard import citation_guard


def test_clean_report_has_no_issues():
    state = {
        "report": "Islem 2987004, gecmisteki 2987000 numarali islemle karsilastirildiginda tutar sicramasi goruldu.",
        "valid_transaction_ids": [2987004, 2987000, 2987111],
    }
    result = citation_guard(state)
    assert result["citation_issues"] == []


def test_hallucinated_id_is_detected():
    state = {
        "report": "Islem 2987004 supheli, ayrica 1234567 numarali islemle de eslesiyor.",
        "valid_transaction_ids": [2987004],
    }
    result = citation_guard(state)
    assert len(result["citation_issues"]) == 1
    assert "1234567" in result["citation_issues"][0]


def test_small_numbers_are_ignored_not_treated_as_ids():
    """5 basamaktan kisa sayilar (tutar, yuzde vb.) TransactionID adayi sayilmaz."""
    state = {
        "report": "Tutar 1500 TL, guven %90, islem 2987004 ile tutarli.",
        "valid_transaction_ids": [2987004],
    }
    result = citation_guard(state)
    assert result["citation_issues"] == []


def test_multiple_hallucinated_ids_all_reported():
    state = {
        "report": "Islemler 1111111 ve 2222222 birbiriyle iliskili.",
        "valid_transaction_ids": [2987004],
    }
    result = citation_guard(state)
    assert len(result["citation_issues"]) == 2
