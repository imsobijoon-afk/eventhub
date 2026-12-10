import datetime

from django import template
from django.utils import timezone

register = template.Library()

MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_CUM = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]


def gregorian_to_jalali(gy, gm, gd):
    jy, gy = (979, gy - 1600) if gy > 1600 else (0, gy - 621)
    gy2 = gy + 1 if gm > 2 else gy
    days = 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 - 80 + gd + _CUM[gm - 1]
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def _local(value):
    if isinstance(value, datetime.datetime) and timezone.is_aware(value):
        return timezone.localtime(value)
    return value


@register.filter
def fa(value):
    return str(value).translate(_FA)


@register.filter
def jdate(value):
    if not value:
        return ""
    v = _local(value)
    jy, jm, jd = gregorian_to_jalali(v.year, v.month, v.day)
    return fa(f"{jd} {MONTHS[jm - 1]} {jy}")


@register.filter
def jshort(value):
    if not value:
        return ""
    v = _local(value)
    jy, jm, jd = gregorian_to_jalali(v.year, v.month, v.day)
    return fa(f"{jy}/{jm:02d}/{jd:02d}")


@register.filter
def jdatetime(value):
    return f"{jdate(value)} - {fa(_local(value).strftime('%H:%M'))}" if value else ""


@register.filter
def toman(value):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ""
    return fa(f"{value:,}".replace(",", "٬")) + " تومان" if value else "رایگان"
