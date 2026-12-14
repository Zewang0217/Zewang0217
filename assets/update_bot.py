#!/usr/bin/env python3
"""Render the most recent complete edition of the public Daily Reads feed."""
import argparse
from datetime import date
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

BASE = "https://zewang0217.github.io/daily-reads/"
FEED = BASE + "feed.xml"
ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- READING_START -->", "<!-- READING_END -->"
LIMIT = 512_000
CATEGORIES = {
    "硬核工程与业务构建": "工程架构",
    "系统设计与图解复刻": "系统设计",
    "工程管理与团队交付": "工程管理",
    "产品 Taste 与 Agent 前沿": "产品与 Agent",
}


def editions(xml):
    if len(xml) > LIMIT or b"<!doctype" in xml.lower():
        raise ValueError("unsupported feed")
    days = {}
    for item in ET.fromstring(xml).findall("./channel/item"):
        category = (item.findtext("category") or "").strip()
        if category not in CATEGORIES:
            continue
        title = " ".join((item.findtext("title") or "").split())
        title = re.sub(r"（[A-Za-z][^（）]*）$", "", title).strip()
        description = " ".join((item.findtext("description") or "").split()).split("阅读价值：", 1)[0].strip()
        description = re.split(r"(?<=。)", description, maxsplit=1)[0]
        url = (item.findtext("link") or "").strip()
        if not title or not description or any(ord(c) <= 32 or ord(c) == 127 for c in url):
            continue
        try:
            p = urlsplit(url)
            if p.scheme != "https" or not p.hostname or p.port not in (None, 443) or p.username is not None:
                continue
            dt = parsedate_to_datetime(item.findtext("pubDate") or "")
            if dt.tzinfo is None:
                continue
        except (TypeError, ValueError, OverflowError, AttributeError):
            continue
        day = dt.astimezone(ZoneInfo("Asia/Shanghai")).date()
        days.setdefault(day, {}).setdefault(category, (title, description, url))
    for day in sorted(days, reverse=True):
        if all(key in days[day] for key in CATEGORIES):
            rows = [(label, *days[day][key]) for key, label in CATEGORIES.items()]
            if len({url for _, _, _, url in rows}) == 4:
                return day, rows
    raise ValueError("no complete edition")


def cell(ch):
    if unicodedata.combining(ch):
        return 0
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return 2
    return 1.3 if ch.isupper() else 1


def wrap(text, width, lines):
    out, part, size = [], "", 0
    tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9_.:/+\-]*|\s+|.", text)
    for token in tokens:
        words = list(token) if sum(map(cell, token)) > width else [token]
        for word in words:
            if word.isspace() and not part:
                continue
            w = sum(map(cell, word))
            if part and size + w > width:
                last = part.rstrip()
                if len(out) + 1 == lines:
                    return [*out, last.rstrip("，、；,. ") + "…"]
                out.append(last)
                part, size = "", 0
            if not word.isspace() or part:
                part += word
                size += w
    if part.strip():
        out.append(part.strip())
    return out


def render(day, rows):
    W, H = 800, 520
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">每日四篇 · {day.isoformat()}</title><desc id="desc">四篇文章的标题和简介。原文链接见 README 的文章列表。</desc>',
        '<rect x="1" y="1" width="798" height="518" rx="12" fill="#2E3440" stroke="#4C566A"/>',
        '<g font-family="system-ui, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif">',
        '<g transform="translate(30 23)" fill="none" stroke="#88C0D0" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M13 1v4m-3 0h6l5 5v6l-5 4h-6l-5-4v-6zM10 11v2m6-2v2m-4 3h2"/></g>',
        '<text x="62" y="42" font-size="20" font-weight="650" fill="#88C0D0">Daily Reads</text>',
        f'<text x="766" y="42" text-anchor="end" font-size="18" fill="#D8DEE9">{day.isoformat()}</text>',
    ]
    for i, (label, title, description, _) in enumerate(rows, 1):
        y = 60 + (i - 1) * 112
        pieces += [
            f'<path d="M30 {y}H770" stroke="#4C566A"/>',
            f'<text x="34" y="{y+26}" font-size="15" fill="#88C0D0">{i:02d} · {escape(label)}</text>',
            f'<text x="34" y="{y+52}" font-size="22" font-weight="650" fill="#ECEFF4">{escape(wrap(title, 62, 1)[0])}</text>',
        ]
        for j, text in enumerate(wrap(description, 73, 2)):
            pieces.append(f'<text x="34" y="{y+76+j*23}" font-size="18" fill="#D8DEE9">{escape(text)}</text>')
    return "\n".join([*pieces, "</g></svg>", ""])


def patch_readme(body, day, rows):
    if body.count(START) != 1 or body.count(END) != 1 or body.index(START) >= body.index(END):
        raise ValueError("reading markers missing or misplaced")
    a, tail = body.split(START, 1)
    _, b = tail.split(END, 1)
    link_rows = "\n".join(
        f'<li><a href="{escape(url, quote=True)}">{escape(title)}</a> · {escape(description)}</li>'
        for _, title, description, url in rows
    )
    details = f'<details>\n<summary>{day:%m-%d} · 原文链接与文字版</summary>\n<ol>\n{link_rows}\n</ol>\n</details>'
    return f'{a}{START}\n{details}\n\n[全部归档]({BASE}) · [RSS]({FEED})\n{END}{b}'


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--feed-file", type=Path)
    p.add_argument("--readme", type=Path, default=ROOT / "README.md")
    p.add_argument("--svg", type=Path, default=ROOT / "assets/daily-reads.svg")
    args = p.parse_args()
    try:
        if args.feed_file:
            data = args.feed_file.read_bytes()
        else:
            with urlopen(Request(FEED, headers={"User-Agent": "zewang-profile-reading"}), timeout=15) as resp:
                if resp.geturl() != FEED:
                    raise ValueError("unexpected feed redirect")
                data = resp.read(LIMIT + 1)
        day, rows = editions(data)
        old = args.readme.read_text(encoding="utf-8")
        date_match = re.search(r'<title id="title">每日四篇 · (\d{4}-\d\d-\d\d)</title>',
                               args.svg.read_text(encoding="utf-8")) if args.svg.exists() else None
        if date_match and date.fromisoformat(date_match[1]) > day:
            raise ValueError("feed is older than published card")
        card, new = render(day, rows), patch_readme(old, day, rows)
        args.svg.write_text(card, encoding="utf-8")
        if new != old:
            args.readme.write_text(new, encoding="utf-8")
    except (OSError, ValueError, ET.ParseError) as exc:
        print(f"Daily Reads kept previous edition ({type(exc).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
