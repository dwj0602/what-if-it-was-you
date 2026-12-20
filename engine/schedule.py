"""Posting schedule shared by publish.py (set Dec 13, 2026 at Daniel's request).

One long video every other day at 3:00 PM New York time, and Shorts every day. The four channels take turns so the
uploads are spread evenly across two days:
  day A (Dec 13, 15, 17 ...): What If It Was You and Inside Out
  day B (Dec 14, 16, 18 ...): Ten Levels Up and What Happens When You Quit
A channel's day comes from its cycle anchor: any date two days apart from it is a posting day.

Each video's Shorts are spread evenly across the two days until that channel's next video (8 AM to 9 PM), so every
channel posts Shorts every day.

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


def short_times(publish_at, n, now):
    """n Short times spread evenly over the 48 h from the video's publish time to the channel's next video,
    on the hour between 8 AM and 9 PM New York time. A time less than 3 h from now moves a day later."""
    start = publish_at.astimezone(NY)
    grid = []
    for k in range(0, 3):
        d = start.date() + dt.timedelta(days=k)
        for h in SHORT_HOURS:
            t = dt.datetime(d.year, d.month, d.day, h, 0, tzinfo=NY)
            if start < t < start + dt.timedelta(hours=48):
                grid.append(t)
    if n <= 0:
        return []
    if n > len(grid):   # more Shorts than hourly spots: spread them evenly by minutes instead
        step = (grid[-1] - grid[0]) / max(n - 1, 1)
        times = [grid[0] + step * i for i in range(n)]
        times = [t.replace(minute=(t.minute // 5) * 5, second=0, microsecond=0) for t in times]
    else:
        times = [grid[int(i * len(grid) / n + 0.5) if n > 1 else 0] for i in range(n)]
    floor = now + dt.timedelta(hours=3)
    out = []
    for t in times:
        while t < floor:
            t += dt.timedelta(days=1)
        out.append(t)
    return out
