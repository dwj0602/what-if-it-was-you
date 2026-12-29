# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # intro hook
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.4), L('intro', 0), 0.6)
    put(m.whoosh(1.2), cut('intro', 1), 0.4)

    # c1
    put(m.clunk(), cut('c1', 3) + 0.5, 0.5)
    put(m.rumble(1.5), cut('c1', 6), 0.3)
    put(m.ding(1200, 0.3), cut('c1', 10), 0.2)

    # c2
    for i in range(2):
        put(m.buzz(0.3), L('c2', 0) + 0.1 + i * 0.5, 0.25)
    put(m.whoosh(0.8), cut('c2', 5), 0.3)
    put(m.boom(1.2), L('c2', 10), 0.5)

    # c3
    put(m.whoosh(0.9), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 7), 0.3)
    put(m.ding(1400, 0.4), L('c3', 12), 0.25)

    # c4
    for i in range(3):
        put(m.popfx(), cut('c4', 3) + i * 0.3, 0.2)
    put(m.boom(1.0), cut('c4', 9), 0.4)

    # c5
    put(m.rumble(2.0), L('c5', 0), 0.3)
    put(m.ding(1568, 0.4), cut('c5', 5), 0.2)
    put(m.boom(1.5), cut('c5', 10), 0.4)

    # c6
    put(m.boom(1.2), cut('c6', 0), 0.4)
    put(m.buzz(1.5), cut('c6', 4), 0.3)
    put(m.ding(1800, 0.5), L('c6', 10), 0.25)

    # c7
    put(m.whoosh(1.2), cut('c7', 0), 0.3)
    put(m.rumble(3.0), cut('c7', 10), 0.5)

    # c8 (door choice)
    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c8', 0) - 0.3 + i * 0.35, 0.12)
    put(m.boom(1.4), L('c8', 5), 0.5)

    # outro bridge
    put(m.whoosh(0.8), cut('outro', 0), 0.3)
    put(m.ding(1318, 1.0), L('outro', 1), 0.2)
