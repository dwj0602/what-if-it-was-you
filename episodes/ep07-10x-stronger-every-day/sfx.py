# FILE: sfx.py
"""Sound cues for Episode 7: 10x Stronger Every Day."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(2.5), 0.0, 0.3)
    put(m.boom(1.2), L('intro', 1), 0.6)

    # C1
    put(m.whoosh(0.8), cut('c1', 1), 0.3)
    put(m.popfx(), cut('c1', 5), 0.4)
    put(m.boom(1.0), L('c1', 8), 0.5)

    # C2
    put(m.buzz(0.4), L('c2', 0), 0.3)
    put(m.clunk(), cut('c2', 4), 0.4)
    put(m.boom(1.1), L('c2', 10), 0.5)

    # C3
    put(m.rumble(2.0), L('c3', 0), 0.3)
    put(m.whoosh(0.9), cut('c3', 6), 0.3)

    # C4
    put(m.popfx(), cut('c4', 3), 0.3)
    put(m.boom(1.3), L('c4', 9), 0.5)

    # C5
    put(m.rumble(2.5), L('c5', 0), 0.3)
    put(m.boom(1.4), L('c5', 8), 0.5)

    # C6
    put(m.boom(1.5), L('c6', 0), 0.4)
    put(m.whoosh(1.0), cut('c6', 8), 0.3)

    # C7
    put(m.rumble(3.0), L('c7', 0), 0.4)
    put(m.boom(1.8), L('c7', 12), 0.6)

    # C8 (Choice)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c8', 0) - 0.2 + i * 0.3, 0.15)
    put(m.boom(1.6), L('c8', 10), 0.5)

    # Outro
    put(m.ding(1318, 1.0), L('outro', 0) + 0.2, 0.2)
