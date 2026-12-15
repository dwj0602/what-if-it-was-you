"""Extra Short x03 sound cues. Loaded by engine/mix.py.

Serious tone. Chapter whoosh/boom, title boom and fact-card ding are automatic.
"""

ARP_QUIET = ('c1', 3)


def STOPS(L, D):
    # silence before the guess reveal
    return [(L('c1', 7) - 0.5, L('c1', 7) + 0.3)]


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # the crack, then the slope letting go
    put(m.crackle(0.6), L('c1', 0) + 0.45, 0.6)
    put(m.boom(), L('c1', 0) + 0.5, 0.5)
    put(m.rumble(3.5), cut('c1', 1), 0.55)
    put(m.whoosh(1.2), cut('c1', 1) + 0.3, 0.45)
    # speed
    put(m.whoosh(1.5), cut('c1', 2), 0.5)
    put(m.rumble(3.0), cut('c1', 2) + 0.4, 0.35)
    # tumbling, then the hand
    put(m.whoosh(0.9), cut('c1', 3), 0.4)
    put(m.popfx(), L('c1', 3) + 1.0, 0.35)
    # it stops: one heavy thud, then the concrete
    put(m.clunk(), L('c1', 4) + 0.2, 0.6)
    put(m.boom(), L('c1', 4) + 1.4, 0.4)
    # the clock
    put(m.beep(), L('c1', 6) + 0.4, 0.2)
    put(m.beep(), L('c1', 6) + 1.4, 0.2)
    put(m.boom(), L('c1', 7) + 0.05, 0.55)
    # the bars
    put(m.ding(), L('c1', 8) + 0.5, 0.3)
    put(m.clunk(), L('c1', 9) + 0.5, 0.5)
    # the beacon search: beeps getting faster
    t = L('c1', 10) - 0.12
    end = L('c1', 11)
    period = 0.9
    while t < end:
        put(m.beep(), t, 0.22)
        period = max(0.28, period * 0.82)
        t += period
    # digging, then light
    for k in range(3):
        put(m.clunk(), L('c1', 11) + 0.3 + k * 0.35, 0.35)
    put(m.whoosh(1.0), L('c1', 11) + 1.2, 0.4)
    put(m.ding(), L('c1', 11) + 2.2, 0.35)
