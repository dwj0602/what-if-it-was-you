# FILE: sfx.py
"""Episode 11 Sound Cues."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro & C1
    put(m.rumble(3.0), 0.0, 0.4)
    put(m.boom(1.2), L('intro', 1), 0.5)
    put(m.popfx(), cut('c1', 2), 0.3)
    put(m.whoosh(0.8), cut('c1', 6), 0.35)

    # C2 to C4
    put(m.ding(1200, 0.4), cut('c2', 2), 0.3)
    put(m.whoosh(1.0), cut('c2', 8), 0.4)
    put(m.boom(1.0), cut('c3', 3), 0.45)
    put(m.popfx(), cut('c3', 7), 0.3)
    put(m.whoosh(0.9), cut('c4', 2), 0.35)
    put(m.ding(1400, 0.5), cut('c4', 8), 0.3)

    # C5 to C7
    put(m.rumble(2.0), cut('c5', 1), 0.35)
    put(m.whoosh(1.2), cut('c5', 7), 0.4)
    put(m.boom(1.5), cut('c6', 2), 0.5)
    put(m.popfx(), cut('c6', 9), 0.3)
    put(m.whoosh(1.4), cut('c7', 3), 0.4)
    put(m.ding(1600, 0.6), cut('c7', 10), 0.35)

    # C8 (Door choice) & Outro
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 0.8, 0.2)
    put(m.boom(1.8), L('c8', 5), 0.6)
    put(m.whoosh(0.8), L('outro', 0), 0.3)
    put(m.ding(1800, 1.0), L('outro', 1), 0.4)
