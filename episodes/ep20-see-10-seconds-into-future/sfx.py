# FILE: sfx.py
"""Sound cues for Episode 20: What If Your Future Vision Doubled Every Single Day."""

def cues(m):
    L, put = m.L, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro & C1
    put(m.rumble(2.0), 0.0, 0.4)
    put(m.boom(1.2), L('intro', 1), 0.5)
    put(m.whoosh(0.8), cut('c1', 0), 0.3)
    put(m.popfx(), cut('c1', 4) + 0.1, 0.4)
    put(m.ding(1200, 0.3), cut('c1', 8), 0.2)

    # C2 & C3
    put(m.whoosh(0.9), cut('c2', 2), 0.35)
    put(m.clunk(), cut('c2', 7), 0.45)
    put(m.ding(1400, 0.4), cut('c3', 3), 0.25)
    put(m.rumble(1.5), cut('c3', 10), 0.3)

    # C4 & C5
    put(m.whoosh(0.7), cut('c4', 2), 0.3)
    put(m.popfx(), cut('c4', 8), 0.4)
    put(m.boom(1.0), cut('c5', 1), 0.4)
    put(m.ding(1600, 0.5), cut('c5', 9), 0.2)

    # C6 & C7
    put(m.whoosh(1.1), cut('c6', 3), 0.35)
    put(m.clunk(), cut('c6', 11), 0.4)
    put(m.boom(1.5), cut('c7', 4), 0.5)
    put(m.whoosh(0.8), cut('c7', 12), 0.3)

    # C8 (Door choice) & Outro
    for i in range(4):
        put(m.beep(880, 0.1), L('c8', 0) + i * 1.5, 0.2)
    put(m.boom(1.8), L('c8', 1), 0.6)
    put(m.whoosh(0.9), cut('outro', 0), 0.35)
    put(m.ding(1800, 1.0), L('outro', 1), 0.2)
