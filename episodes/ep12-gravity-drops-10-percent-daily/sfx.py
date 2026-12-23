# FILE: sfx.py
"""Sound cues for Episode 12: Gravity drops 10 percent every day."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro & Hook
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.2), L('intro', 1), 0.5)

    # Chapter 1: Day 1
    put(m.clunk(), cut('c1', 2), 0.5)
    put(m.whoosh(0.8), cut('c1', 6), 0.3)
    put(m.ding(1200, 0.4), cut('c1', 10), 0.2)

    # Chapter 2: Day 3
    for i in range(2):
        put(m.buzz(0.3), L('c2', 0) + i * 0.4, 0.3)
    put(m.popfx(), cut('c2', 5), 0.4)
    put(m.boom(1.0), L('c2', 9), 0.5)

    # Chapter 3: Day 5
    put(m.whoosh(0.7), cut('c3', 2), 0.3)
    put(m.rumble(2.0), cut('c3', 7), 0.25)
    put(m.ding(1400, 0.5), cut('c3', 11), 0.2)

    # Chapter 4: Day 7
    for i in range(3):
        put(m.popfx(), cut('c4', 3) + i * 0.3, 0.25)
    put(m.boom(1.1), cut('c4', 8), 0.4)

    # Chapter 5: Day 8
    put(m.rumble(2.5), L('c5', 0), 0.3)
    put(m.ding(1500, 0.4), cut('c5', 5), 0.2)
    put(m.whoosh(0.9), cut('c5', 10), 0.3)

    # Chapter 6: Day 9
    put(m.boom(1.2), cut('c6', 0), 0.5)
    for i in range(5):
        put(m.popfx(), cut('c6', 4) + i * 0.1, 0.15)
    put(m.ding(1600, 0.6), cut('c6', 10), 0.2)

    # Chapter 7: Day 10
    put(m.whoosh(1.2), cut('c7', 0), 0.35)
    put(m.rumble(3.0), cut('c7', 7), 0.4)
    put(m.boom(1.5), cut('c7', 12), 0.5)

    # Chapter 8: Day 11 (Door Choice)
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 0.5, 0.15)
    put(m.boom(1.6), L('c8', 5), 0.5)

    # Outro
    put(m.ding(1800, 1.0), L('outro', 0), 0.2)
