# FILE: sfx.py
"""Sound cues for Episode 16: What If You Grew 1 Foot Taller Every Day for 100 Days."""


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.2), L('intro', 0), 0.5)
    put(m.whoosh(0.9), L('intro', 1), 0.4)

    # c1: Day 1 (7 Feet)
    put(m.clunk(), cut('c1', 2) + 0.5, 0.5)
    put(m.popfx(), cut('c1', 5) + 0.2, 0.4)
    put(m.whoosh(0.7), cut('c1', 10), 0.35)

    # c2: Day 3 (9 Feet)
    put(m.buzz(0.4), L('c2', 0) + 0.2, 0.3)
    put(m.whoosh(0.8), cut('c2', 4), 0.3)
    put(m.boom(1.1), L('c2', 14), 0.5)

    # c3: Day 7 (13 Feet)
    put(m.rumble(2.0), cut('c3', 3), 0.3)
    put(m.popfx(), cut('c3', 7) + 0.3, 0.35)
    put(m.ding(1200, 0.5), L('c3', 14), 0.4)

    # c4: Day 15 (21 Feet)
    put(m.whoosh(0.9), cut('c4', 2), 0.3)
    put(m.boom(1.0), cut('c4', 7), 0.45)
    put(m.clunk(), cut('c4', 12), 0.4)

    # c5: Day 30 (36 Feet)
    put(m.rumble(2.5), L('c5', 0), 0.4)
    put(m.boom(1.3), cut('c5', 5), 0.5)
    put(m.ding(1400, 0.6), L('c5', 14), 0.4)

    # c6: Day 60 (66 Feet)
    put(m.boom(1.4), cut('c6', 1), 0.5)
    put(m.whoosh(1.1), cut('c6', 6), 0.35)
    put(m.ding(1500, 0.7), L('c6', 14), 0.4)

    # c7: Day 100 (100 Feet / Door)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c7', 0) - 0.3 + i * 0.35, 0.15)
    put(m.boom(1.6), L('c7', 11), 0.6)

    # Outro
    put(m.whoosh(0.8), L('outro', 0), 0.4)
    put(m.ding(1600, 0.8), L('outro', 1), 0.3)
