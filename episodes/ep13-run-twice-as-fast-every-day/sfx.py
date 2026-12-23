# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.5), L('intro', 1), 0.6)

    # c1
    put(m.whoosh(0.8), cut('c1', 2), 0.3)
    put(m.ding(1200, 0.4), cut('c1', 5), 0.2)
    put(m.popfx(), cut('c1', 10), 0.3)

    # c2
    put(m.whoosh(0.9), cut('c2', 1), 0.3)
    put(m.boom(1.0), cut('c2', 6), 0.4)

    # c3
    put(m.rumble(1.5), cut('c3', 2), 0.25)
    put(m.ding(1400, 0.4), cut('c3', 7), 0.2)

    # c4
    put(m.whoosh(1.1), cut('c4', 3), 0.3)
    put(m.boom(1.2), cut('c4', 8), 0.5)

    # c5
    put(m.rumble(2.0), cut('c5', 1), 0.3)
    put(m.ding(1600, 0.5), cut('c5', 7), 0.2)

    # c6
    put(m.whoosh(1.2), cut('c6', 2), 0.35)
    put(m.boom(1.6), cut('c6', 9), 0.5)

    # c7
    put(m.rumble(2.5), cut('c7', 3), 0.3)
    put(m.ding(1800, 0.6), cut('c7', 8), 0.2)

    # c8 (door)
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 0.5, 0.15)
    put(m.boom(2.0), L('c8', 5), 0.6)

    # outro
    put(m.whoosh(0.8), cut('outro', 0) + 0.2, 0.35)
    put(m.ding(2000, 1.0), L('outro', 1), 0.2)
