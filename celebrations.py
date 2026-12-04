"""Birthdays (sheet tab 2) and team celebrations (sheet tab 3).

- Birthday eve reminder in the morning (a Friday reminder also covers Sat, Sun and Mon).
- A personalised AI birthday wish on the day itself (weekends too).
- Monday morning list of celebrations whose status box is not ticked.
"""
import csv
import io
import logging
import os
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import requests

import agent
import persona

log = logging.getLogger("break-bot")

BIRTHDAY_SHEET_URL = os.getenv("BIRTHDAY_SHEET_URL", "")
CELEBRATION_SHEET_URL = os.getenv("CELEBRATION_SHEET_URL", "")
BIRTHDAY_REMINDER_TIMES = os.getenv("BIRTHDAY_REMINDER_TIMES", "09:00")
BIRTHDAY_WISH_TIMES = os.getenv("BIRTHDAY_WISH_TIMES", "09:05")
CELEBRATION_TIMES = os.getenv("CELEBRATION_TIMES", "09:15")

DONE_VALUES = {"true", "yes", "done", "y", "1", "x", "✓", "✔"}


_tabs_cache = {}


def sheet_tabs():
    """[(name, gid)] of the MENU_SHEET_URL spreadsheet, in tab order."""
    m = re.search(r"/spreadsheets/d/([\w-]+)", agent.MENU_SHEET_URL)
    if not m:
        return []
    if m.group(1) not in _tabs_cache:
        r = requests.get(f"https://docs.google.com/spreadsheets/d/{m.group(1)}/htmlview", timeout=(10, 30))
        r.raise_for_status()
        _tabs_cache[m.group(1)] = re.findall(r'items\.push\(\{name: "([^"]*)".*?gid: "(-?\d+)"', r.text)
    return _tabs_cache[m.group(1)]


def find_tab(keyword: str, position: int) -> str:
    """gid of the tab whose name contains `keyword`, else the tab at `position` (1-based)."""
    try:
        tabs = sheet_tabs()
    except Exception:
        log.exception("Could not list the sheet's tabs")
        return ""
    for name, gid in tabs:
        if keyword in name.lower():
            return gid
    return tabs[position - 1][1] if len(tabs) >= position else ""


def _sheet_url(gid_or_url: str, keyword: str = "", position: int = 0) -> str:
    """A full URL, a tab gid, or (empty) the tab found by name/position in MENU_SHEET_URL."""
    value = (gid_or_url or "").strip()
    if not value and keyword:
        value = find_tab(keyword, position)
    if value.isdigit():
        m = re.search(r"/spreadsheets/d/([\w-]+)", agent.MENU_SHEET_URL)
        if not m:
            return ""
        value = f"https://docs.google.com/spreadsheets/d/{m.group(1)}/edit#gid={value}"
    return agent._menu_csv_url(value) if value else ""


def _rows(source: str, keyword: str = "", position: int = 0):
    url = _sheet_url(source, keyword, position)
    if not url:
        return []
    r = requests.get(url, timeout=(10, 30))
    r.raise_for_status()
    r.encoding = "utf-8"
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            for row in csv.DictReader(io.StringIO(r.text))]


def _col(row: dict, *names) -> str:
    for key, value in row.items():
        if any(n in key for n in names):
            return value
    return ""


def parse_date(value: str):
    value = (value or "").strip()
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%d %B", "%B %d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return agent._parse_date(value) if value else None


def _birthday_in(born: date, year: int) -> date:
    try:
        return born.replace(year=year)
    except ValueError:  # 29 Feb on a non-leap year
        return date(year, 2, 28)


def birthdays():
    """[(name, birth date)] from the birthday tab."""
    out = []
    for row in _rows(BIRTHDAY_SHEET_URL, "birth", 2):
        name, born = _col(row, "name"), parse_date(_col(row, "birth", "date"))
        if name and born:
            out.append((name, born))
    return out


def birthdays_on(day: date, people=None):
    return [name for name, born in (people if people is not None else birthdays())
            if _birthday_in(born, day.year) == day]


def _today() -> date:
    return datetime.now(ZoneInfo(agent.TIMEZONE)).date()


def _names(names) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def reminder_text(today: date = None, people=None):
    """Heads-up for upcoming birthdays, or None. Fridays look ahead to Monday."""
    today = today or _today()
    people = people if people is not None else birthdays()
    ahead = 3 if today.weekday() == 4 else 1
    lines = []
    for i in range(1, ahead + 1):
        day = today + timedelta(days=i)
        names = birthdays_on(day, people)
        if names:
            when = "tomorrow" if i == 1 else f"on {day.strftime('%A')}"
            lines.append(f"🎂 *{_names(names)}* {'has a birthday' if len(names) == 1 else 'have birthdays'} {when} "
                         f"({day.strftime('%d %B')}).")
    if not lines:
        return None
    return persona.sign("Heads up, " + agent.TEAM_NAME + "!\n" + "\n".join(lines)
                        + "\nGet the card and the cake sorted 🤫")


def wish_text(name: str) -> str:
    """A personalised AI birthday wish; a warm static wish if the AI is unavailable."""
    first = name.split()[0]
    if agent.OPENAI_API_KEY:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            now = datetime.now(ZoneInfo(agent.TIMEZONE))
            prompt = ChatPromptTemplate.from_messages([
                ("system", "{persona}\n\nTask: write a birthday wish to {name} (call them {first}) from the whole "
                           "team '{team}' in the team chat. Personal, warm and a little witty, like a teammate who "
                           "likes them. Two short sentences at most. Start with 🎉 and use at most 3 emojis. Never "
                           "mention age. No em or en dashes. Don't sign it or mention your own name. "
                           "Reply with the message text only."),
                ("human", "Write it now."),
            ])
            text = (prompt | agent.make_llm(temperature=1.0)).invoke({
                "persona": persona.persona_brief("birthday", now), "name": name, "first": first,
                "team": agent.TEAM_NAME}).content.strip().strip('"')
            if first.lower() in text.lower():
                persona.remember("birthday", text)
                return persona.sign(agent.clean(text))
        except Exception:
            log.exception("AI birthday wish failed for %s", name)
    return persona.sign(f"🎉 Happy birthday, {first}! Wishing you a brilliant year ahead from all of "
                        f"{agent.TEAM_NAME} 🎂")


def open_celebrations():
    """Celebration rows whose status is not ticked, oldest first."""
    items = []
    for row in _rows(CELEBRATION_SHEET_URL, "celebrat", 3):
        reason = _col(row, "reason", "celebration")
        if not reason or _col(row, "status", "done").lower() in DONE_VALUES:
            continue
        items.append((parse_date(_col(row, "date")), reason, _col(row, "respons", "owner", "person")))
    return sorted(items, key=lambda x: x[0] or date.max)


CELEBRATION_INTROS = [
    "🎊 Aney {team}, new week, and these treats are still pending machan",
    "🎉 Monday roll call, {team}! We still owe the team a few celebrations, no?",
    "🥳 Good morning {team}! Before the sprint eats the week, these celebrations are still on the list",
    "🍰 {team}, the cake debt register is open again machanla",
    "🎊 Shall we sort these out this week, {team}? Still pending",
]
CELEBRATION_OUTROS = [
    "Let's get it done before Friday, shall we? 😄",
    "Kiribath, cake, anything. Just make it happen 🙌",
    "Team is waiting, no pressure 😉",
    "Pick a day and tell the group 🎂",
]


def _celebration_lines(grouped) -> str:
    return "\n".join(f"• {reason}: *{_names(who)}*" for reason, who in grouped.items())


CELEBRATION_ANGLES = [
    "treat it like a friendly debt collector chasing the cake debt",
    "hype it like the office is hungry for kiribath and cake",
    "a gentle aunty-style nudge, caring but persistent",
    "sprint stand-up style: these are the open tickets for the week",
    "Monday blues cure: a celebration is exactly what the week needs",
    "playful peer pressure, the whole team is watching",
    "like a cricket commentator calling out who's up next to bat",
]


def _ai_celebration_text(lines: str):
    if not agent.OPENAI_API_KEY:
        return None
    try:
        from langchain_core.prompts import ChatPromptTemplate
        now = datetime.now(ZoneInfo(agent.TIMEZONE))
        prompt = ChatPromptTemplate.from_messages([
            ("system", "{persona}\n\nTask: write the Monday morning reminder for team '{team}' that these team "
                       "celebrations are still pending (each person listed owes the team that celebration):\n"
                       "{lines}\n\nWrite ONE opening line (max 18 words, start with one celebration emoji) and ONE "
                       "closing line (max 12 words) with a warm, playful Sri Lankan office vibe; use exactly one of these Sri Lankan words: {word}. "
                       "Never mention dates. No em or en dashes. Don't "
                       "repeat the list. Never name any person (the list already does). After the emoji, the opening line's first word must be '{start}'. Never start with 'Just a' or 'Friendly reminder'. Angle for this one: {angle}. Reply with exactly two lines separated by a newline: the opening line, then the closing line."),
            ("human", "Write it now."),
        ])
        out = (prompt | agent.make_llm(temperature=1.1)).invoke({
            "persona": persona.persona_brief("celebrations", now), "team": agent.TEAM_NAME,
            "lines": lines, "angle": __import__("random").choice(CELEBRATION_ANGLES), "start": __import__("random").choice(["Monday", "Okay", "Right", "Team", "Quick", "Good", "So", "Cake", "Before", "New", "Listen", "Attention"]), "word": __import__("random").choice(["machan", "aney", "no?", "shall we?", "ado", "machanla"])}).content.strip()
        parts = [p.strip().strip('"') for p in out.splitlines() if p.strip()]
        if parts:
            import random
            persona.remember("celebrations", parts[0])
            closing = parts[-1] if len(parts) >= 2 else random.choice(CELEBRATION_OUTROS)
            return f"{parts[0]}\n{lines}\n{closing}"
    except Exception:
        log.exception("AI celebrations text failed")
    return None


def celebrations_text(items=None):
    """One message with all pending celebrations, same reason merged into one line, no dates."""
    import random
    items = open_celebrations() if items is None else items
    if not items:
        return None
    grouped = {}
    for _, reason, who in items:
        grouped.setdefault(reason, []).append(who or "someone")
    lines = _celebration_lines(grouped)
    text = _ai_celebration_text(lines) or (
        random.choice(CELEBRATION_INTROS).format(team=agent.TEAM_NAME) + "\n" + lines + "\n"
        + random.choice(CELEBRATION_OUTROS))
    return persona.sign(agent.clean(text))


def _send(text) -> str:
    return agent.send_payload({"text": agent.clean(text)})


def scheduled_birthday_reminder() -> None:
    if agent._is_weekend():
        return
    text = reminder_text()
    log.info("Birthday reminder: %s", _send(text) if text else "no birthdays coming up")


def scheduled_birthday_wish() -> None:
    names = birthdays_on(_today())
    for name in names:
        log.info("Birthday wish for %s: %s", name, _send(wish_text(name)))


def scheduled_celebrations() -> None:
    text = celebrations_text()
    log.info("Celebrations reminder: %s", _send(text) if text else "nothing pending")


def jobs():
    """(func, times, days, label) for agent.schedule()."""
    out = []
    if not agent.MENU_SHEET_URL and not (BIRTHDAY_SHEET_URL or CELEBRATION_SHEET_URL):
        return out
    if BIRTHDAY_SHEET_URL.lower() not in agent.OFF_VALUES:
        out += [(scheduled_birthday_reminder, BIRTHDAY_REMINDER_TIMES, "mon-fri", "birthday reminder"),
                (scheduled_birthday_wish, BIRTHDAY_WISH_TIMES, "mon-sun", "birthday wish")]
    if CELEBRATION_SHEET_URL.lower() not in agent.OFF_VALUES:
        out.append((scheduled_celebrations, CELEBRATION_TIMES, "mon", "celebrations reminder"))
    return out
