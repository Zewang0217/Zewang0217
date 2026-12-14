#!/usr/bin/env python3
"""Refresh only the single public Daily Reads selection in README.md."""
import argparse
from datetime import datetime
from email.utils import parsedate_to_datetime
import html
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

BASE = "https://zewang0217.github.io/daily-reads/"
FEED = BASE + "feed.xml"
START, END = "<!-- READING_START -->", "<!-- READING_END -->"
MAX_BYTES = 512_000


def make_pick(xml):
    if len(xml) > MAX_BYTES or b"<!doctype" in xml.lower():
        raise ValueError("unsupported feed")
    root = ET.fromstring(xml)
    picks = []
    for index, item in enumerate(root.findall("./channel/item")):
        title = " ".join((item.findtext("title") or "").split())
        title = re.sub(r"（[A-Za-z][^（）]*）$", "", title).strip()
        url = (item.findtext("link") or "").strip()
        try:
            p = urlsplit(url)
            host, port = p.hostname, p.port
        except ValueError:
            continue
        if not title or p.scheme != "https" or not host or port not in (None, 443) or p.username is not None:
            continue
        if any(ord(ch) <= 32 or ord(ch) == 127 for ch in url):
            continue
        try:
            dt = parsedate_to_datetime(item.findtext("pubDate") or "")
            if not isinstance(dt, datetime) or dt.tzinfo is None:
                continue
        except (ValueError, TypeError, OverflowError):
            continue
        date = dt.astimezone(ZoneInfo("Asia/Shanghai")).date()
        category = (item.findtext("category") or "").strip()
        rank = {"系统设计与图解复刻": 0, "硬核工程与业务构建": 1}.get(category, 2)
        picks.append((date, -rank, -index, title, url))
    if not picks:
        raise ValueError("no usable article")
    date, _, _, title, url = max(picks)
    if len(title) > 78:
        title = title[:77] + "…"
    return f'<p><sub>{date:%m-%d}</sub> · <a href="{html.escape(url, quote=True)}">{html.escape(title)}</a></p>'


def update(readme, line):
    body = readme.read_text(encoding="utf-8")
    if body.count(START) != 1 or body.count(END) != 1 or body.index(START) >= body.index(END):
        raise ValueError("reading markers missing or misplaced")
    a, tail = body.split(START, 1)
    _, b = tail.split(END, 1)
    rendered = a + START + "\n" + line + "\n" + END + b
    if rendered != body:
        readme.write_text(rendered, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--feed-file", type=Path)
    parser.add_argument("--readme", type=Path, default=Path(__file__).resolve().parent.parent / "README.md")
    args = parser.parse_args()
    try:
        if args.feed_file:
            data = args.feed_file.read_bytes()
        else:
            request = Request(FEED, headers={"User-Agent": "zewang-profile-reading"})
            with urlopen(request, timeout=15) as response:
                if response.geturl() != FEED:
                    raise ValueError("unexpected RSS redirect")
                data = response.read(MAX_BYTES + 1)
        update(args.readme, make_pick(data))
    except (OSError, ValueError, ET.ParseError) as exc:
        # Keep the last displayable recommendation. Never post error data into README.
        print(f"Daily Reads kept previous selection ({type(exc).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
