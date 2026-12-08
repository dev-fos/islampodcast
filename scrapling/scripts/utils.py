# -*- coding: utf-8 -*-
"""أدوات مشتركة لكل الـ spiders في المجلد ده."""
from __future__ import annotations

import os
from urllib.parse import urljoin


def abs_url(base: str, href: str | None) -> str:
    """يرجّع رابط مطلق، أو نص فاضي لو الرابط مش موجود."""
    if not href:
        return ""
    return urljoin(base, href.strip())


def text_of(value, default: str = "") -> str:
    """ينضّف نص جاي من selector: يشيل المسافات والـ None."""
    if value is None:
        return default
    return str(value).strip() or default


def parse_duration(raw: str | None) -> str:
    """يحوّل المدة لصيغة h:mm:ss أو mm:ss، ويرجّع النص زي ما هو لو الصيغة غير معروفة.

    14:05 -> 14:05 | 75:30 -> 1:15:30 | -1:02:03 -> 1:02:03
    """
    if not raw:
        return ""
    text = str(raw).strip().lstrip("-").strip()
    parts = text.split(":")
    try:
        if len(parts) == 2:
            minutes, seconds = int(parts[0]), int(parts[1])
            hours, minutes = divmod(minutes, 60)
            if hours:
                return f"{hours}:{minutes:02d}:{seconds:02d}"
            return f"{minutes:02d}:{seconds:02d}"
        if len(parts) == 3:
            hours, minutes, seconds = int(parts[0]), int(parts[1]), int(parts[2])
            return f"{hours}:{minutes:02d}:{seconds:02d}"
    except ValueError:
        return text
    return text


def build_session():
    """session المتصفح المستخدم في كل الـ spiders (مكان واحد للتعديل)."""
    from scrapling.fetchers import AsyncDynamicSession

    return AsyncDynamicSession(network_idle=True)


def output_path(default: str) -> str:
    """مكان ملف النتائج، ويتغيّر من المتغير OUTPUT."""
    return os.environ.get("OUTPUT", default)
