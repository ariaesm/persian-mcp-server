"""Pure-Python Persian utilities: Jalali calendar, ID/IBAN validation, currency, normalization."""

from __future__ import annotations

import datetime as _dt
import re
from typing import Dict, Tuple

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"

JALALI_MONTHS = (
    "فروردین",
    "اردیبهشت",
    "خرداد",
    "تیر",
    "مرداد",
    "شهریور",
    "مهر",
    "آبان",
    "آذر",
    "دی",
    "بهمن",
    "اسفند",
)

_ONES = ("", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه")
_TEENS = (
    "ده",
    "یازده",
    "دوازده",
    "سیزده",
    "چهارده",
    "پانزده",
    "شانزده",
    "هفده",
    "هجده",
    "نوزده",
)
_TENS = ("", "", "بیست", "سی", "چهل", "پنجاه", "شصت", "هفتاد", "هشتاد", "نود")
_HUNDREDS = (
    "",
    "صد",
    "دویست",
    "سیصد",
    "چهارصد",
    "پانصد",
    "ششصد",
    "هفتصد",
    "هشتصد",
    "نهصد",
)
_SCALES = ("", "هزار", "میلیون", "میلیارد", "تریلیون")


def to_ascii_digits(text: str) -> str:
    for i in range(10):
        text = text.replace(PERSIAN_DIGITS[i], str(i)).replace(ARABIC_DIGITS[i], str(i))
    return text


def to_persian_digits(text: str | int) -> str:
    s = str(text)
    for i in range(10):
        s = s.replace(str(i), PERSIAN_DIGITS[i])
    return s


def normalize_persian_text(text: str, ascii_digits: bool = True) -> str:
    """Normalize Arabic variants (ي/ك/ة), diacritics, tatweel, and whitespace."""
    if not text:
        return ""
    result = (
        text.replace("ي", "ی")
        .replace("ى", "ی")
        .replace("ك", "ک")
        .replace("ة", "ه")
        .replace("ؤ", "و")
        .replace("إ", "ا")
        .replace("أ", "ا")
        .replace("ـ", "")
    )
    result = re.sub(r"[\u064B-\u065F\u0670]", "", result)
    if ascii_digits:
        result = to_ascii_digits(result)
    result = re.sub(r"[ \t]+", " ", result).strip()
    return result


def gregorian_to_jalali(gy: int, gm: int, gd: int) -> Tuple[int, int, int]:
    """Convert Gregorian date (Y, M, D) to Jalali (Shamsi) date (Y, M, D)."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666
        + (365 * gy)
        + ((gy2 + 3) // 4)
        - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400)
        + gd
        + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd


def jalali_to_gregorian(jy: int, jm: int, jd: int) -> Tuple[int, int, int]:
    """Convert Jalali (Shamsi) date (Y, M, D) to Gregorian date (Y, M, D)."""
    jy += 1595
    days = (
        -355668
        + (365 * jy)
        + ((jy // 33) * 8)
        + (((jy % 33) + 3) // 4)
        + jd
        + ((jm - 1) * 31 if jm < 7 else ((jm - 7) * 30) + 186)
    )
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    sal_a = [
        0,
        31,
        29 if (gy % 4 == 0 and gy % 100 != 0) or (gy % 400 == 0) else 28,
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ]
    gm = 0
    while gm < 13 and gd > sal_a[gm]:
        gd -= sal_a[gm]
        gm += 1
    return gy, gm, gd


def jalali_today() -> Dict[str, str]:
    today = _dt.date.today()
    jy, jm, jd = gregorian_to_jalali(today.year, today.month, today.day)
    return {
        "gregorian": today.isoformat(),
        "jalali": f"{jy:04d}/{jm:02d}/{jd:02d}",
        "jalali_persian": f"{jd} {JALALI_MONTHS[jm - 1]} {jy}",
    }


def validate_iran_national_code(code: str) -> bool:
    """Validate a 10-digit Iranian National Code (کد ملی) using modulo-11 checksum."""
    cleaned = to_ascii_digits(code).strip()
    if not re.fullmatch(r"\d{10}", cleaned):
        return False
    if len(set(cleaned)) == 1:
        return False
    digits = [int(ch) for ch in cleaned]
    checksum = sum(digits[i] * (10 - i) for i in range(9)) % 11
    check_digit = digits[9]
    return (checksum < 2 and check_digit == checksum) or (
        checksum >= 2 and check_digit == 11 - checksum
    )


def validate_iran_iban(iban: str) -> bool:
    """Validate an Iranian IBAN (شبا / IR + 24 digits) using ISO 13616 mod-97."""
    cleaned = re.sub(r"\s+", "", to_ascii_digits(iban)).upper()
    if not cleaned.startswith("IR"):
        cleaned = f"IR{cleaned}"
    if not re.fullmatch(r"IR\d{24}", cleaned):
        return False
    rearranged = cleaned[4:] + "1827" + cleaned[2:4]
    return int(rearranged) % 97 == 1


def _three_digits_to_words(n: int) -> str:
    parts = []
    h = n // 100
    rem = n % 100
    if h:
        parts.append(_HUNDREDS[h])
    if 10 <= rem <= 19:
        parts.append(_TEENS[rem - 10])
    else:
        t = rem // 10
        o = rem % 10
        if t:
            parts.append(_TENS[t])
        if o:
            parts.append(_ONES[o])
    return " و ".join(parts)


def number_to_persian_words(value: int) -> str:
    """Convert an integer (up to trillions) into spoken Persian words."""
    if value == 0:
        return "صفر"
    prefix = "منفی " if value < 0 else ""
    n = abs(value)
    groups = []
    scale_idx = 0
    while n > 0 and scale_idx < len(_SCALES):
        chunk = n % 1000
        if chunk:
            words = _three_digits_to_words(chunk)
            scale = _SCALES[scale_idx]
            groups.append(f"{words} {scale}".strip())
        n //= 1000
        scale_idx += 1
    return prefix + " و ".join(reversed(groups))


def convert_currency(amount: int, from_unit: str = "toman") -> Dict[str, str | int]:
    """Convert between Iranian Toman and Rial with formatted Persian output."""
    unit = from_unit.strip().lower()
    if unit == "toman":
        toman = amount
        rial = amount * 10
    elif unit == "rial":
        rial = amount
        toman = amount // 10
    else:
        raise ValueError("from_unit must be 'toman' or 'rial'")
    return {
        "toman": toman,
        "rial": rial,
        "toman_formatted": f"{to_persian_digits(f'{toman:,}')} تومان",
        "toman_words": f"{number_to_persian_words(toman)} تومان",
    }
