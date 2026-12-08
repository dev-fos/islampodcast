# -*- coding: utf-8 -*-
"""أدوات مشتركة لكل الـ spiders في المجلد ده."""
from __future__ import annotations

import os
import re
from urllib.parse import unquote, urljoin, urlparse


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


def slugify(text: str | None, max_len: int = 80) -> str:
    """يجهّز نص يصلح يكون اسم ملف: مسافات ورموز تبقى - بدون تكرار."""
    text = str(text or "").strip()
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"[^\w\u0600-\u06FF-]", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text[:max_len].strip("-")


def playlist_name(response, fallback: str = "", suffixes: tuple[str, ...] = ()) -> str:
    """اسم قائمة التشغيل من الصفحة الرئيسية: og:title ثم <title> ثم آخر جزء من الرابط."""
    name = text_of(response.css('meta[property="og:title"]::attr(content)').get())
    if not name:
        name = text_of(response.css("title::text").get())
    if not name:
        path = unquote(urlparse(response.url).path.rstrip("/"))
        name = path.split("/")[-1] if path else ""

    name = name.strip()
    for suffix in suffixes:
        if suffix and name.endswith(suffix):
            name = name[: -len(suffix)].strip(" -–—|")
    return name or fallback


def output_file(owner: str, name: str, fallback: str = "") -> str:
    """مسار المخرجات: $OUTPUT_DIR/<صاحب العنكبوت>/<اسم قائمة التشغيل>.jsonl"""
    base = os.environ.get("OUTPUT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
    folder = os.path.join(base, slugify(owner) or "unknown")
    os.makedirs(folder, exist_ok=True)
    filename = slugify(name) or slugify(fallback) or "output"
    return os.path.join(folder, f"{filename}.jsonl")
