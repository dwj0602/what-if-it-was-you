# FILE: sfx.py
"""Episode 19 sound cues. Loaded by engine/mix.py."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # Intro
    put(m.rumble(4.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.4, 0.5)
    put(m.boom(1.4), L('intro', 1), 0.6)

    # c1: Night 1
    put(m.clunk(), cut('c1', 3) + 2.0, 0.6)
    put(m.rumble(2.0), cut('c1', 4), 0.25)
    put(m.popfx(), cut('c1', 6) + 0.1, 0.45)
    put(m.ding(1046, 0.5), cut('c1', 10), 0.3)

    # c2: Week 1
    for i in range(2):
        put(m.buzz(0.35), L('c2', 0) + 0.2 + i * 0.6, 0.3)
    put(m.whoosh(0.5), cut('c2', 1) + 1.4, 0.3)
    put(m.boom(1.4), L('c2', 9), 0.55)

    # c3: Month 1
    put(m.whoosh(0.8), cut('c3', 1), 0.3)
    put(m.clunk(), cut('c3', 4) + 0.4, 0.55)
    put(m.ding(1200, 0.6), cut('c3', 8), 0.35)

    # c4: Month 6 (Brain Trick)
    for i in range(3):
        put(m.popfx(), cut('c4', 3) + 0.4 + i * 0.4, 0.3)
    put(m.boom(0.8), cut('c4', 6), 0.3)
    put(m.ding(1568, 0.8), cut('c4', 10), 0.4)

    # c5: Year 1
    put(m.rumble(3.0), L('c5', 0), 0.3)
    put(m.boom(1.0), cut('c5', 4) + 0.2, 0.4)
    put(m.ding(1318, 0.7), cut('c5', 8), 0.3)

    # c6: Year 3
    put(m.boom(1.0), cut('c6', 0) + 0.35, 0.5)
    put(m.buzz(2.0), cut('c6', 2) + 0.2, 0.25)
    put(m.ding(1600, 1.0), cut('c6', 12), 0.3)

    # c7: Year 5
    put(m.whoosh(0.9), cut('c7', 0) + 0.3, 0.35)
    put(m.rumble(3.0), cut('c7', 10), 0.4)

    # c8: Door
    for i in range(4):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.4), L('c8', 4), 0.5)

    # Outro
    put(m.ding(1568, 1.2), L('outro', 0) + 0.2, 0.3)
