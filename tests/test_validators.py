from datetime import datetime

import pytest

from cleaner.validators import (
    clean_city,
    clean_name,
    clean_text,
    fix_email_domain,
    is_valid_email,
    normalize_email,
    normalize_phone,
    parse_date,
    phone_type,
)


@pytest.mark.parametrize("raw, expected", [
    ("  ana   maría  ", "ana maría"),
    ("N/A", None),
    ("   ", None),
    (None, None),
    (float("nan"), None),
])
def test_clean_text(raw, expected):
    assert clean_text(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("JOSÉ LÓPEZ", "José López"),
    ("  carlos de la cruz  ", "Carlos de la Cruz"),
    ("ana-maría reyes", "Ana-María Reyes"),
    ("Cliente 123", None),
])
def test_clean_name(raw, expected):
    assert clean_name(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("  Ana.Lopez@Gmail.com ", "ana.lopez@gmail.com"),
    ("mailto:luis@empresa.hn", "luis@empresa.hn"),
    ("ana lopez@gmail.com", "analopez@gmail.com"),
    ("", None),
])
def test_normalize_email(raw, expected):
    assert normalize_email(raw) == expected


def test_fix_email_domain():
    assert fix_email_domain("ana@gmial.com") == "ana@gmail.com"
    assert fix_email_domain("ana@hotmail.con") == "ana@hotmail.com"
    assert fix_email_domain("ana@empresa.hn") == "ana@empresa.hn"
    assert fix_email_domain(None) is None


@pytest.mark.parametrize("email, valid", [
    ("ana.lopez@gmail.com", True),
    ("luis+promo@empresa.com.hn", True),
    ("ana@", False),
    ("ana@@gmail.com", False),
    ("ana..lopez@gmail.com", False),
    ("ana@gmail", False),
    (None, False),
])
def test_is_valid_email(email, valid):
    assert is_valid_email(email) is valid


@pytest.mark.parametrize("raw, expected", [
    ("9435-6736", "+504 9435-6736"),
    ("+504 9435 6736", "+504 9435-6736"),
    ("(504) 94356736", "+504 9435-6736"),
    ("00504 9435 6736", "+504 9435-6736"),
    ("2550-1234", "+504 2550-1234"),
    (94356736, "+504 9435-6736"),
    (94356736.0, "+504 9435-6736"),
    ("9435673", None),
    ("1435-6736", None),
    ("", None),
    (None, None),
])
def test_normalize_phone(raw, expected):
    assert normalize_phone(raw) == expected


def test_phone_type():
    assert phone_type("+504 9435-6736") == "mobile"
    assert phone_type("+504 2550-1234") == "landline"
    assert phone_type(None) is None


@pytest.mark.parametrize("raw, expected", [
    ("SPS", "San Pedro Sula"),
    ("S.P.S.", "San Pedro Sula"),
    ("tegucigalpa M.D.C.", "Tegucigalpa"),
    ("Pto. Cortés", "Puerto Cortés"),
    ("santa rosa de copan", "Santa Rosa de Copán"),
    ("trujillo", "Trujillo"),
    ("", None),
])
def test_clean_city(raw, expected):
    assert clean_city(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("2025-10-15", "2025-10-15"),
    ("15/10/2025", "2025-10-15"),
    ("15-10-2025", "2025-10-15"),
    ("15/10/25", "2025-10-15"),
    ("15 Oct 2025", "2025-10-15"),
    ("10/25/2025", "2025-10-25"),
    ("2025-10-15 00:00:00", "2025-10-15"),
    (datetime(2025, 10, 15, 9, 30), "2025-10-15"),
    ("31/02/2025", None),
    ("ayer", None),
    (None, None),
])
def test_parse_date(raw, expected):
    assert parse_date(raw) == expected
