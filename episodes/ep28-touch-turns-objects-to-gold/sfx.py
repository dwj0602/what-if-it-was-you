# FILE: sfx.py
"""Sound cues for Episode 28: Gold Touch Escalation."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.5), L('intro', 1), 0.6)

    # c1
    put(m.clunk(), cut('c1', 2), 0.5)
    put(m.popfx(), cut('c1', 5), 0.4)
    put(m.whoosh(0.8), cut('c1', 10), 0.35)

    # c2
    for i in range(2):
        put(m.buzz(0.3), L('c2', 0) + i * 0.5, 0.3)
    put(m.whoosh(0.6), cut('c2', 5), 0.3)
    put(m.boom(1.2), L('c2', 10), 0.5)

    # c3
    put(m.whoosh(0.7), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 8), 0.4)

    # c4
    put(m.rumble(2.0), cut('c4', 3), 0.25)
    put(m.boom(1.0), cut('c4', 10), 0.4)

    # c5
    put(m.whoosh(0.9), cut('c5', 2), 0.35)
    put(m.ding(1568, 0.4), cut('c5', 8), 0.2)

    # c6
    put(m.boom(1.2), cut('c6', 1), 0.4)
    put(m.rumble(2.5), cut('c6', 7), 0.3)

    # c7
    put(m.whoosh(1.2), cut('c7', 3), 0.35)
    put(m.boom(1.4), cut('c7', 12), 0.5)

    # c8 (door choice)
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 0.5, 0.15)
    put(m.boom(1.6), L('c8', 5), 0.6)

    # outro
    put(m.ding(1318, 1.0), L('outro', 0), 0.2)
