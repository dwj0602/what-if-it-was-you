"""Extra Short x02 sound cues. Loaded by engine/mix.py.

Serious tone, no drive beat. Chapter whoosh/boom, title boom and fact-card ding are automatic.
"""

ARP_QUIET = ('c1', 9)


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # registration scan, then the deadline pill
    put(m.whoosh(1.2), L('c1', 0) + 1.0, 0.35)
    put(m.clunk(), L('c1', 1) - 0.25, 0.6)
    # signed up != drafted
    put(m.popfx(), cut('c1', 2) + 0.15, 0.4)
    put(m.popfx(), cut('c1', 2) + 0.65, 0.4)
    # 1973, then Congress + President
    put(m.boom(), cut('c1', 3) + 0.1, 0.45)
    put(m.popfx(), L('c1', 4) + 0.3, 0.4)
    put(m.popfx(), L('c1', 4) + 0.8, 0.4)
    # the lottery drum and the drawn birthdays
    put(m.rumble(2.5), cut('c1', 5), 0.3)
    for k in range(7):
        put(m.beep(), L('c1', 6) + k * 0.3 + 0.2, 0.18)
    put(m.whoosh(0.8), cut('c1', 7), 0.45)
    # the envelope, the claim forms
    put(m.whoosh(0.9), cut('c1', 8), 0.5)
    for k in range(3):
        put(m.clunk(), L('c1', 8) + 2.0 + k * 0.6, 0.45)
    # the exam ticks
    for k in range(3):
        put(m.ding(), L('c1', 9) + 0.9 + k * 0.6, 0.25)
    # 193 days counter lands, then the spotlight
    put(m.boom(), L('c1', 10) + 2.6, 0.5)
    put(m.rumble(2.0), cut('c1', 11), 0.35)
    put(m.boom(), L('c1', 11) + 0.6, 0.55)
