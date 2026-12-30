# FILE: sfx.py
"""Sound cues for Episode 25: Real Life Video Game Stats."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro & C1
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1), 0.4)
    put(m.boom(1.2), L('c1', 0), 0.5)
    put(m.whoosh(0.8), cut('c1', 4), 0.3)

    # C2
    put(m.popfx(), cut('c2', 2), 0.3)
    put(m.ding(1200, 0.4), cut('c2', 6), 0.3)

    # C3
    put(m.whoosh(0.9), cut('c3', 3), 0.35)
    put(m.boom(1.0), cut('c3', 8), 0.4)

    # C4
    put(m.popfx(), cut('c4', 2), 0.3)
    put(m.ding(1400, 0.5), cut('c4', 7), 0.3)

    # C5
    put(m.rumble(2.0), cut('c5', 1), 0.3)
    put(m.boom(1.5), cut('c5', 8), 0.45)

    # C6
    put(m.boom(1.2), cut('c6', 0), 0.4)
    put(m.popfx(), cut('c6', 6), 0.3)

    # C7
    put(m.whoosh(1.2), cut('c7', 2), 0.35)
    put(m.ding(1600, 0.6), cut('c7', 10), 0.4)

    # C8 (Choice / Door)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c8', 0) - 0.3 + i * 0.4, 0.15)
    put(m.boom(1.4), L('c8', 5), 0.5)

    # Outro
    put(m.ding(1318, 1.0), L('outro', 0) + 0.2, 0.3)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
