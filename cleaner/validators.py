import re
import unicodedata
from datetime import date, datetime

EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$")
DOMAIN_TYPOS = {
    "gmial.com": "gmail.com", "gmai.com": "gmail.com", "gamil.com": "gmail.com",
    "gmail.co": "gmail.com", "gmail.con": "gmail.com", "gmail.cm": "gmail.com",
    "hotmial.com": "hotmail.com", "hotmal.com": "hotmail.com", "hotmail.co": "hotmail.com",
    "hotmail.con": "hotmail.com", "yaho.com": "yahoo.com", "yahoo.co": "yahoo.com",
    "outlok.com": "outlook.com", "outlook.co": "outlook.com",
}

COUNTRY_CODE = "504"
PHONE_TYPES = {"2": "landline", "3": "mobile", "7": "mobile", "8": "mobile", "9": "mobile"}

LOWERCASE_WORDS = {"de", "del", "la", "las", "los", "y"}

CITY_ALIASES = {
    "san pedro sula": ["sps", "s p s", "san pedro", "sn pedro sula"],
    "tegucigalpa": ["tegus", "tgu", "tegucigalpa mdc", "tegucigalpa m d c", "distrito central"],
    "la ceiba": ["ceiba"],
    "choloma": [],
    "el progreso": ["progreso"],
    "comayagua": [],
    "choluteca": [],
    "puerto cortes": ["pto cortes", "cortes"],
    "danli": [],
    "siguatepeque": ["sigua"],
    "santa rosa de copan": ["santa rosa"],
    "villanueva": ["villa nueva"],
}
CITY_NAMES = {
    "puerto cortes": "Puerto Cortés",
    "danli": "Danlí",
    "santa rosa de copan": "Santa Rosa de Copán",
}

DATE_FORMATS = [
    "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d",
    "%d/%m/%y", "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%m/%d/%Y",
]


def strip_accents(text):
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def match_key(text):
    text = strip_accents(text).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def clean_text(value):
    if not isinstance(value, str):
        return None
    value = " ".join(value.split())
    if value.lower() in {"", "n/a", "na", "none", "null", "-", "--", "sin dato"}:
        return None
    return value


def clean_name(value):
    value = clean_text(value)
    if value is None or any(ch.isdigit() for ch in value):
        return None
    words = []
    for i, word in enumerate(value.lower().split()):
        if i > 0 and word in LOWERCASE_WORDS:
            words.append(word)
        else:
            words.append("-".join(part.capitalize() for part in word.split("-")))
    return " ".join(words)


def normalize_email(value):
    value = clean_text(value)
    if value is None:
        return None
    value = value.lower().replace(" ", "")
    if value.startswith("mailto:"):
        value = value[len("mailto:"):]
    return value.strip(".,;<>")


def fix_email_domain(email):
    if not isinstance(email, str) or email.count("@") != 1:
        return email
    user, domain = email.split("@")
    return f"{user}@{DOMAIN_TYPOS.get(domain, domain)}"


def is_valid_email(email):
    return isinstance(email, str) and ".." not in email and EMAIL_RE.match(email) is not None


def normalize_phone(value):
    if isinstance(value, float):
        if value != value:  # NaN
            return None
        value = str(int(value))
    elif isinstance(value, int):
        value = str(value)
    if not isinstance(value, str):
        return None

    digits = re.sub(r"\D", "", value)
    if digits.startswith("00" + COUNTRY_CODE):
        digits = digits[2 + len(COUNTRY_CODE):]
    elif len(digits) == 11 and digits.startswith(COUNTRY_CODE):
        digits = digits[len(COUNTRY_CODE):]

    if len(digits) != 8 or digits[0] not in PHONE_TYPES:
        return None
    return f"+{COUNTRY_CODE} {digits[:4]}-{digits[4:]}"


def phone_type(phone):
    if not isinstance(phone, str):
        return None
    return PHONE_TYPES.get(phone[len(COUNTRY_CODE) + 2])


def _build_city_lookup():
    lookup = {}
    for city, aliases in CITY_ALIASES.items():
        proper = CITY_NAMES.get(city, city.title())
        for alias in [city, *aliases]:
            lookup[alias] = proper
    return lookup


CITY_LOOKUP = _build_city_lookup()


def clean_city(value):
    value = clean_text(value)
    if value is None:
        return None
    key = match_key(value)
    if key in CITY_LOOKUP:
        return CITY_LOOKUP[key]
    return clean_name(value)


def parse_date(value):
    if isinstance(value, datetime):
        if value != value:  # NaT
            return None
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    value = clean_text(value)
    if value is None:
        return None
    value = value.split(" 00:00")[0]
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None
