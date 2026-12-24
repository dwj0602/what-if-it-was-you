# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(3.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.2, 0.4)
    put(m.boom(1.2), L('intro', 1), 0.6)

    put(m.clunk(), cut('c1', 2) + 1.0, 0.5)
    put(m.whoosh(0.6), cut('c1', 7), 0.3)

    put(m.buzz(0.35), L('c2', 0) + 0.2, 0.3)
    put(m.whoosh(0.5), cut('c2', 5), 0.3)

    put(m.whoosh(0.8), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 8), 0.3)

    put(m.popfx(), cut('c4', 3), 0.3)
    put(m.boom(0.8), cut('c4', 9), 0.3)

    put(m.rumble(2.0), L('c5', 0), 0.3)
    put(m.ding(1568, 0.4), cut('c5', 7), 0.12)

    put(m.boom(1.0), cut('c6', 1), 0.5)
    put(m.popfx(), cut('c6', 8), 0.3)

    put(m.whoosh(0.9), cut('c7', 2), 0.35)
    put(m.boom(1.4), cut('c7', 10), 0.5)

    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.6), L('c8', 7), 0.6)

    put(m.ding(1568, 1.6), L('outro', 1) + 0.2, 0.2)
