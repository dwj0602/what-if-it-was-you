# FILE: sfx.py
"""Sound cues for Episode 31: What If Your Calorie Burn Multiplied Tenfold Every Day."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.4), L('intro', 1), 0.6)

    # c1
    put(m.popfx(), cut('c1', 2), 0.4)
    put(m.whoosh(0.8), cut('c1', 6), 0.35)
    put(m.ding(1200, 0.4), cut('c1', 10), 0.3)

    # c2
    put(m.buzz(0.4), L('c2', 0) + 0.2, 0.3)
    put(m.popfx(), cut('c2', 5), 0.4)
    put(m.boom(1.0), L('c2', 10), 0.5)

    # c3
    put(m.whoosh(0.7), cut('c3', 2), 0.3)
    put(m.clunk(), cut('c3', 8), 0.45)

    # c4
    put(m.rumble(2.0), cut('c4', 3), 0.3)
    put(m.boom(1.2), L('c4', 10), 0.5)

    # c5
    put(m.whoosh(0.9), cut('c5', 1), 0.35)
    put(m.ding(1500, 0.5), cut('c5', 7), 0.25)

    # c6
    put(m.rumble(2.5), L('c6', 0), 0.3)
    put(m.boom(1.5), L('c6', 10), 0.5)

    # c7
    put(m.whoosh(1.2), cut('c7', 2), 0.4)
    put(m.ding(1800, 0.6), L('c7', 10), 0.3)

    # c8 (Door chapter)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.2), L('c8', 0) + i * 0.8, 0.15)
    put(m.boom(1.6), L('c8', 10), 0.6)

    # Outro
    put(m.ding(1318, 1.0), L('outro', 0) + 0.2, 0.2)
