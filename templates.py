"""AMEXA's message templates. No AI: every message is picked from these pools.

Placeholders: {team}, {item} (today's menu item, verbatim), {first} (birthday person's first name),
{day} (weekday name). Templates that use {item} are only picked when the sheet has today's item.
"""
import random

import persona

LUNCH = [
    "Lunch. A sensible next move.", "A proper lunch break sounds good about now.",
    "Food first. Decisions after.", "Lunch deserves a little attention today.",
    "A small pause for lunch?", "The afternoon can wait a few minutes. Lunch time.",
    "Lunch is a good reason to step away.", "Something other than a screen for a bit. Lunch?",
    "Time to give lunch a fair chance.", "Lunch break. Keep it simple today.",
    "A plate and a proper pause. That sounds reasonable.", "No grand announcement. Just lunch time.",
    "This feels like a good point to stop for lunch.", "One thing at a time. Lunch first.",
    "A little space between the morning and the afternoon. Lunch time.",
    "You can leave the tabs open. Take a lunch break.", "Lunch time. Nothing clever to add today.",
    "The next task can follow lunch.", "A break with actual food sounds like a plan.",
    "Lunch, whenever you can step away.", "Machanla, lunch. The tabs can stay open.",
    "Machanla, plates up. The code will still compile after lunch.",
    "Lunch o'clock. Save your work and your appetite.", "Commit, push, lunch. In that order.",
    "Your build can run while you eat. Lunch time.", "Lunch is ready when you are.",
    "Half the day done. The better half starts with lunch.", "Time to swap the keyboard for a plate.",
    "Lunch time, machanla. The bugs aren't going anywhere.",
    "Stand up, stretch, walk to lunch. Peak productivity.",
    "A short walk to the lunch table counts as exercise, no?",
    "Lunch. The only meeting nobody wants to skip.", "Pause the sprint. Lunch time.",
    "Lunch break. The inbox can survive an hour.", "Close the laptop lid halfway. Lunch.",
    "It's lunch time, aney. Go on.", "Morning shift complete. Lunch unlocked.",
    "Lunch time. Slack can wait, Chat can wait, you can't.",
    "The best refactor today is a lunch break.", "Lunch. No standup required.",
]
TEA = [
    "Tea break. A small improvement to the afternoon.", "A proper pause, with tea.",
    "Tea time. Nothing that needs a meeting.", "A few minutes away from the screen?",
    "Something warm and a little breathing room.", "The afternoon has reached its tea chapter.",
    "A tea break seems like sound judgement.", "Tea time. Keep a little room for a break.",
    "A small pause would do nicely now.", "There is no agenda for this tea break.",
    "Tea. A perfectly reasonable next step.", "A little less keyboard for a few minutes?",
    "This part of the afternoon could use a tea break.", "A proper cup deserves a proper pause.",
    "Tea time. No speech required.", "The next tab can wait for a tea break.",
    "A few quiet minutes for tea sounds good.", "Tea break, whenever you can step away.",
    "Something other than work for a few minutes. Tea?", "A short pause. A simple tea break.",
    "Machanla, tea time. Kettle's on.", "Plain tea or milk tea, the break is the same. Go.",
    "3:30 slump detected. Prescription: tea.", "Tea time. Your eyes need a break from that monitor.",
    "A cup of tea fixes more than a hotfix.", "Tea break, aney. Stretch those legs.",
    "Afternoon reboot: tea.", "Tea time. The PR review can brew a little longer too.",
    "Step away, sip something, come back sharper.", "Tea is the afternoon's only mandatory meeting.",
]
JUICE = [
    "🧃 Juice time. Grab your glass before it's gone.", "🧃 Juice is out, machanla.",
    "🧃 Today's juice is here. Get a glass.", "🧃 Juice break. A small one, but it counts.",
    "🧃 Juice is ready. Don't let it get warm.", "🧃 Machanla, juice. Go before it disappears.",
    "🧃 {item} today. Grab a glass.", "🧃 It's {item} today. Worth a walk.",
    "🧃 {item} is out. Glass up.", "🧃 Juice o'clock: {item}.",
    "🧃 Quick one: {item} is waiting.", "🧃 Hydration with flavour. {item} today.",
]
MORNING = [
    "☀️ AMEXA here. Good morning, {team}.", "☀️ Morning, {team}. AMEXA reporting for duty.",
    "☀️ AMEXA here. Coffee first, then everything else.", "☀️ Good morning, machanla. AMEXA here.",
    "☀️ AMEXA here. New day, fresh tabs.", "☀️ Morning, {team}. Let's ease into {day}.",
    "☀️ AMEXA here. Happy {day}, {team}.", "☀️ Good morning. AMEXA here, booting up with you.",
    "☀️ AMEXA here. Morning, {team}. Questions below if you're curious.",
    "☀️ Morning, machanla. AMEXA's here for the food questions.",
    "☀️ AMEXA here. {day} has started, whether we're ready or not.",
    "☀️ Good morning, {team}. AMEXA here, menu answers on tap.",
]
FRIDAY = [
    "🏁 Easy there, {team}. It's only 4:30.", "🏁 Laptop stays open a little longer, machanla.",
    "🏁 Friday 4:30. Push the commit, then the door.", "🏁 Not yet. The parking lot can wait.",
    "🏁 Finish strong. The weekend isn't going anywhere.", "🏁 Close the PR before you close the laptop.",
    "🏁 Friday energy detected. Hold it for one more hour.", "🏁 Don't sprint home yet, aney.",
    "🏁 Save, commit, push. Then weekend.", "🏁 Slow down, {team}. Still work o'clock.",
]
BIRTHDAY = [
    "🎉 Happy birthday, {first}! Wishing you a brilliant year from all of {team} 🎂",
    "🎉 Happy birthday, {first}! Cake first, code later today 🎂",
    "🎉 It's {first}'s birthday! Have a great one, machan 🥳",
    "🎉 Happy birthday, {first}! May your builds be green and your year even greener 🎂",
    "🎉 Big day for {first}! Happy birthday from the whole team 🥳",
    "🎉 Happy birthday, {first}! Hope today is all cake and zero merge conflicts 🎂",
    "🎉 {first}, happy birthday! The team's glad you're around 🥳",
    "🎉 Happy birthday, {first}! Take it easy today, you've earned it 🎂",
    "🎉 Aney, it's {first}'s birthday! Wishing you a fantastic year ahead 🥳",
    "🎉 Happy birthday, {first}! May this year ship everything you've planned 🚀",
    "🎉 Cheers to {first}! Happy birthday from {team} 🎂",
    "🎉 Happy birthday, {first}! Today's standup is officially about you 🥳",
]
BIRTHDAY_REMINDER_INTROS = [
    "Heads up, {team}!", "Psst, {team}.", "Quiet note for {team} 🤫", "Birthday radar, {team}:",
    "Mark your calendars, machanla:", "Something to plan, {team}:",
]
BIRTHDAY_REMINDER_OUTROS = [
    "Get the card and the cake sorted 🤫", "Keep it a surprise 🤫", "Cake committee, assemble 🎂",
    "Someone sort the card, no? 🤫", "Don't spoil it in the group 😉",
]
CELEBRATION_INTROS = [
    "🎊 Aney {team}, new week, and these treats are still pending machan",
    "🎉 Monday roll call, {team}! We still owe the team a few celebrations, no?",
    "🥳 Good morning {team}! Before the sprint eats the week, these celebrations are still on the list",
    "🍰 {team}, the cake debt register is open again machanla",
    "🎊 Shall we sort these out this week, {team}? Still pending",
    "📋 Open tickets for this week's sprint, {team}:",
    "🎂 Cake debt collector here, {team}. Outstanding balances:",
    "🎉 New week, same pending treats, machanla",
    "🥳 Monday reminder, {team}: the celebration backlog",
    "🍰 Aney, these are still waiting for their kiribath moment",
]
CELEBRATION_OUTROS = [
    "Let's get it done before Friday, shall we? 😄", "Kiribath, cake, anything. Just make it happen 🙌",
    "Team is waiting, no pressure 😉", "Pick a day and tell the group 🎂",
    "The whole team is watching 👀", "Close these tickets this week, machanla 😄",
    "Cake doesn't buy itself, no? 🎂",
]


def _fill(text: str, **kw) -> str:
    kw.setdefault("team", __import__("agent").TEAM_NAME)
    return text.format(**kw)


def pick(pool, **kw) -> str:
    """A random template not recently sent, with placeholders filled. Skips {item} ones when no item."""
    usable = [t for t in pool if ("{item}" not in t or kw.get("item"))]
    fresh = [t for t in usable if not persona.repeated(_fill(t, **kw))]
    return _fill(random.choice(fresh or usable), **kw)


def break_message(kind: str, item=None) -> str:
    """Lunch/tea line. Today's item is shown verbatim in the card, so the line stays generic."""
    return pick(LUNCH if kind == "lunch" else TEA)
