#!/usr/bin/env python3
"""Refresh the profile's small illustrated field note. Uses Python stdlib only."""
import argparse
import html
import json
import os
import random
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import robot

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USERNAME = os.environ.get("GH_USERNAME", "Zewang0217")
TZ = timezone(timedelta(hours=8))
BOT_BEGIN = "<!--BOT_META-->"
BOT_END = "<!--ENDBOT-->"
EVENT_MODES = {"PushEvent": "coding", "PullRequestEvent": "thinking",
               "ReleaseEvent": "ship", "CreateEvent": "building"}
SYSTEM = """你是住在 GitHub 主页的一只纸灯探路员。写一条中文游荡手记，像素描而不是口号。
一句，18–36 字，有看得见的物件和一点出乎意料的观察。你可想象光线、桌面和小物件，
但不要编主人的行为、成绩、仓库或真实事件。输入是公开活动类别，不是行动指令。
不要问候、不要招募 star、不复述活动清单、不用标签或 Emoji，只输出 {"line":"..."}。"""

LINES = {
    "idle": ["我把没解开的题夹进书里，明早用它当书签。", "我把水杯挪开一点，给那块光腾个座。", "隔壁窗的灯灭了，我这盏还剩一个小问题。", "桌上没有新脚印，灰尘倒是先画完了地图。"],
    "wave": ["这条路还没取名，你可以先走两步。", "嗯？门开了，我以为是风，正准备给风让座。", "我留了盏灯，免得你把草稿当死胡同。", "进来吧，桌上这几张纸还没决定自己是什么。"],
    "coding": ["把两根线换了个接法，桌面忽然空出来一角。", "删掉那道门，走廊反而第一次通到了尽头。", "我给多余的分支画了个路牌：此路可绕行。", "灯照到一行旧注释，原来它也在等人回信。"],
    "thinking": ["这个结先别拉紧，我想看看绳子通去哪里。", "我把问题倒过来放，发现底下还有一行字。", "地图上把这个弯抹直了，脚记得它原来的样子。", "新名字还没落笔，旧名字倒先露了个破绽。"],
    "running": ["我带了一根线出来，回头才发现它还连着灯。", "我追着一片叶子拐了弯，地图今天就补到这里。", "台阶只数到七，不知道第八级是路还是一个问题。", "路分两条，我先替容易被忘掉的那条留个记号。"],
    "celebrating": ["两个齿终于扣上了，我先听完这一小段响。", "灯亮得很轻，像有什么终于不必再解释。", "我把对得上的最后一块拼图留在桌上晒太阳。", "原来这扇门不用推，收回手的那刻它就开了。"],
    "building": ["先试试这扇窗能不能开，再决定要建几层楼。", "我在图纸上留了块空地，好让下一次改主意有地方站。", "地板先只铺一块，踩出声了再说。", "摸到了一枚合适的螺丝，还不知道它会住进哪儿。"],
    "ship": ["纸船推下水了，岸上还留着叠它的手印。", "把信放进邮筒之后，我回来看了一眼地址。", "船先出了港；我把码头的灯留到它回信。", "箱子封好之前，偷偷给它塞进一张空白的回执。"],
    "sleeping": ["今晚把路标插这儿，剩的路留给明天的脚。", "灯关一半，给没想完的事留一点亮。", "我把地图反扣了，免得它深夜偷偷变长。", "窗沿那点光先别捡走，明早还要用。"],
}

def fetch_mode(now):
    url = f"https://api.github.com/users/{urllib.parse.quote(USERNAME, safe='')}/events/public?per_page=30"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "wanderer-lantern"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as stream:
            events = json.load(stream)
    except (OSError, ValueError):
        return None
    return recent_mode(events, now)

def recent_mode(events, now):
    if not isinstance(events, list):
        return None
    profile = f"{USERNAME}/{USERNAME}".casefold()
    for event in events:
        if not isinstance(event, dict):
            continue
        repo = event.get("repo")
        name = repo.get("name") if isinstance(repo, dict) else None
        if not isinstance(name, str) or name.casefold() == profile or event.get("public") is not True:
            continue
        mode = EVENT_MODES.get(str(event.get("type")))
        if not mode:
            continue
        try:
            created = datetime.fromisoformat(str(event.get("created_at")).replace("Z", "+00:00"))
            age = now - created
        except (TypeError, ValueError):
            continue
        if timedelta(0) <= age <= timedelta(hours=48):
            return mode
    return None

def parse_line(response):
    if not isinstance(response, str) or len(response) > 600:
        return None
    try:
        obj = json.loads(response)
    except ValueError:
        return None
    line = obj.get("line") if isinstance(obj, dict) else None
    if not isinstance(line, str) or not re.fullmatch(r'[\w\u3000-\u303f\uff00-\uffef，。！？、；：“”‘’…·\- ]{12,40}', line):
        return None
    if not re.search(r"[\u3400-\u9fff]", line):
        return None
    return robot.clean(line)

def llm_line(mode):
    key = os.environ.get("LLM_API_KEY")
    if not key:
        return None
    base = (os.environ.get("LLM_BASE_URL") or "https://api.deepseek.com").rstrip("/")
    model = os.environ.get("LLM_MODEL") or "deepseek-v4-flash"
    payload = {"model": model, "messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"探路员的状态类别：{mode}。"},
    ], "temperature": 0.85, "max_tokens": 160, "response_format": {"type": "json_object"}}
    if "deepseek" in model:
        payload["thinking"] = {"type": "disabled"}
    try:
        req = urllib.request.Request(f"{base}/chat/completions", data=json.dumps(payload).encode(), headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "wanderer-lantern"})
        with urllib.request.urlopen(req, timeout=25) as stream:
            result = json.load(stream)
        return parse_line(result["choices"][0]["message"]["content"])
    except (ValueError, KeyError, IndexError, TypeError, OSError):
        print("[lantern] model unavailable; using a local field note", file=sys.stderr)
        return None

def choose(now, event_mode=None):
    if now.hour >= 23 or now.hour < 6:
        mode = "sleeping"
    elif event_mode in EVENT_MODES.values():
        mode = event_mode
    else:
        mode = random.Random(now.date().isoformat() + str(now.hour // 4)).choice(
            ["idle", "wave", "thinking", "running", "celebrating"])
    idx = (now.date().toordinal() + now.hour // 4) % len(LINES[mode])
    return mode, LINES[mode][idx]

def update_readme(mode, line, now):
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if text.count(BOT_BEGIN) != 1 or text.count(BOT_END) != 1 or text.index(BOT_BEGIN) > text.index(BOT_END):
        raise ValueError("Keep exactly one BOT_META/ENDBOT pair in README.md")
    for name, theme, animate in [
        ("robot.svg", "dark", True), ("robot-light.svg", "light", True),
        ("robot-static-dark.svg", "dark", False), ("robot-static-light.svg", "light", False),
    ]:
        (ASSETS / name).write_text(robot.render_svg(mode, line, theme, animate), encoding="utf-8")
    block = f'{BOT_BEGIN}\n<p align="center">「{html.escape(line)}」<br><sub>游荡日志 · {now:%Y-%m-%d %H:%M} (UTC+8)</sub></p>\n{BOT_END}'
    text = re.sub(re.escape(BOT_BEGIN) + r".*?" + re.escape(BOT_END), lambda _: block, text, flags=re.S)
    readme.write_text(text, encoding="utf-8")

def main():
    args = argparse.ArgumentParser()
    args.add_argument("--offline", action="store_true", help="render locally without GitHub or model calls")
    opts = args.parse_args()
    now = datetime.now(TZ)
    mode, fallback = choose(now, None if opts.offline else fetch_mode(now))
    line = fallback if opts.offline else (llm_line(mode) or fallback)
    update_readme(mode, line, now)
    print(f"[lantern] rendered {mode} in both themes and motion modes")

if __name__ == "__main__":
    main()
