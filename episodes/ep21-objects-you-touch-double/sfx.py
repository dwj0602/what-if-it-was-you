# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(3.0), 0.0, 0.4)
    put(m.boom(1.5), L('intro', 0), 0.6)
    put(m.whoosh(1.0), L('intro', 1), 0.4)

    # c1: Hour 1
    put(m.popfx(), cut('c1', 0), 0.4)
    put(m.ding(1200, 0.3), cut('c1', 3), 0.2)
    put(m.whoosh(0.8), cut('c1', 7), 0.3)
    put(m.boom(1.0), cut('c1', 12), 0.5)

    # c2: Hour 3
    put(m.buzz(0.4), L('c2', 0), 0.3)
    put(m.clunk(), cut('c2', 5), 0.4)
    put(m.ding(1400, 0.4), cut('c2', 10), 0.3)

    # c3: Day 2
    put(m.whoosh(0.9), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 7), 0.3)
    put(m.boom(1.2), cut('c3', 12), 0.5)

    # c4: Day 5
    put(m.rumble(2.0), cut('c4', 1), 0.3)
    put(m.popfx(), cut('c4', 6), 0.3)
    put(m.boom(1.1), cut('c4', 11), 0.4)

    # c5: Day 8
    put(m.clunk(), cut('c5', 2), 0.4)
    put(m.ding(1600, 0.5), cut('c5', 8), 0.3)
    put(m.whoosh(0.7), cut('c5', 12), 0.3)

    # c6: Day 10
    put(m.rumble(2.5), L('c6', 0), 0.4)
    put(m.buzz(1.5), cut('c6', 5), 0.3)
    put(m.boom(1.5), cut('c6', 10), 0.6)

    # c7: Day 14
    put(m.whoosh(1.0), cut('c7', 3), 0.4)
    put(m.popfx(), cut('c7', 8), 0.3)
    put(m.ding(1800, 0.6), cut('c7', 12), 0.3)

    # c8: Day 30 Door Choice
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 1.0, 0.2)
    put(m.boom(1.8), L('c8', 8), 0.6)

    # Outro
    put(m.whoosh(0.8), L('outro', 0), 0.3)
    put(m.ding(2000, 0.8), L('outro', 1), 0.3)
