"""Posting schedule shared by publish.py (set Dec 13, 2026 at Daniel's request).

One long video every other day at 3:00 PM New York time, and Shorts every day. The four channels take turns so the
uploads are spread evenly across two days:
  day A (Dec 13, 15, 17 ...): What If It Was You and Inside Out
  day B (Dec 14, 16, 18 ...): Ten Levels Up and What Happens When You Quit
A channel's day comes from its cycle anchor: any date two days apart from it is a posting day.

Each video's Shorts go out in fixed slots across the two days until that channel's next video: 5, 7 and 9 PM on the
publish day, then 12 (6 Shorts only), 4 and 7 PM the next day (approved Dec 21, 2026), so every channel posts Shorts every day.

The build routine runs every night. RUNBOOK step 0 stops when the last video's publish_at is still in the future,
so a video is built on the evening its predecessor goes public, Make uploads it at its next morning check, and it goes
public at 3 PM the day after.
"""
import datetime as dt
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
UTC = dt.timezone.utc
SHORT_HOURS = range(8, 22)   # Shorts go out on the hour between 8 AM and 9 PM New York time


def parse_utc(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


def on_cycle(day, anchor):
    """True when `day` is one of this channel's posting days (every other day from the anchor date)."""
    return (day - dt.date.fromisoformat(anchor)).days % 2 == 0


def next_check(after, make_check):
    """First Make check (make_check = [hour, minute] New York time) strictly after `after`."""
    h, m = make_check
    d = after.astimezone(NY).date()
    for i in range(0, 4):
        day = d + dt.timedelta(days=i)
        cand = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=NY)
        if cand > after:
            return cand
    raise RuntimeError('no Make check found')


def next_slot(now, log, episode, anchor, make_check, hour=15):
    """Next free long-video slot: hour:00 New York on a posting day, after Make's next check (with an hour to spare),
    at least 36 h after the channel's previous video, and not already taken by a video in episodes.json."""
    check = next_check(now + dt.timedelta(minutes=20), make_check)
    others = [e for e in log if int(e.get('episode', -1)) != int(episode)]
    taken = {parse_utc(e['publish_at']).astimezone(NY).date() for e in others if parse_utc(e['publish_at']) > now}
    after = check + dt.timedelta(hours=1)
    if others:
        last = max(parse_utc(e['publish_at']) for e in others)
        after = max(after, last + dt.timedelta(hours=36))
    day = check.astimezone(NY).date()
    for _ in range(400):   # the video bank schedules weeks ahead
        cand = dt.datetime(day.year, day.month, day.day, hour, 0, tzinfo=NY)
        if on_cycle(day, anchor) and cand > after and day not in taken:
            return cand
        day += dt.timedelta(days=1)
    raise RuntimeError('no free slot in 400 days')


# Approved Shorts/Reels slots (Dec 21, 2026): (days after the long video's publish day, hour) in New York time.
# Day 1 = the long video's publish day (3:00 PM); Day 2 = the next day.
SHORT_SLOTS = {
    6: [(0, 17), (0, 19), (0, 21), (1, 12), (1, 16), (1, 19)],   # 5/7/9 PM, next day 12/4/7 PM
    5: [(0, 17), (0, 19), (0, 21), (1, 16), (1, 19)],            # 5/7/9 PM, next day 4/7 PM
    4: [(0, 17), (0, 21), (1, 16), (1, 19)],
    3: [(0, 17), (0, 21), (1, 19)],
    2: [(0, 19), (1, 19)],
    1: [(0, 19)],
}


def short_slots(n):
    """The (day offset, hour) slots for n Shorts. More than 6: keep adding the 6-slot pattern two days later."""
    if n <= 0:
        return []
    if n in SHORT_SLOTS:
        return list(SHORT_SLOTS[n])
    base = SHORT_SLOTS[6]
    return [(d + 2 * (i // 6), h) for i in range(n) for d, h in [base[i % 6]]]


def short_times(publish_at, n, now, skip=0):
    """Times for n Shorts in the approved New York slots relative to the long video's publish day.
    skip: drop the first skip slots (What If door endings take the first slots: Door A 5 PM, Door B 7 PM Day 1).
    A time less than 3 h from now moves a day later."""
    start = publish_at.astimezone(NY)
    slots = short_slots(n + skip)[skip:]
    times = []
    for d, h in slots:
        day = start.date() + dt.timedelta(days=d)
        times.append(dt.datetime(day.year, day.month, day.day, h, 0, tzinfo=NY))
    floor = now + dt.timedelta(hours=3)
    out = []
    for t in times:
        while t < floor:
            t += dt.timedelta(days=1)
        out.append(t)
    return out
