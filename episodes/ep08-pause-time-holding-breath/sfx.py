# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(3.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.2, 0.4)
    put(m.boom(1.2), L('intro', 1), 0.5)

    put(m.whoosh(0.8), cut('c1', 1), 0.3)
    put(m.clunk(), cut('c1', 5) + 0.4, 0.5)
    put(m.popfx(), cut('c1', 10) + 0.2, 0.3)

    put(m.buzz(0.4), L('c2', 0) + 0.1, 0.3)
    put(m.whoosh(0.9), cut('c2', 4), 0.35)
    put(m.boom(1.0), L('c2', 8), 0.5)

    put(m.whoosh(0.7), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 8) + 0.3, 0.3)
    put(m.ding(1318, 0.8), L('c3', 12), 0.4)

    put(m.rumble(2.0), cut('c4', 2), 0.25)
    put(m.boom(1.2), L('c4', 8), 0.5)
    put(m.whoosh(0.9), cut('c4', 12), 0.3)

    put(m.rumble(2.5), L('c5', 0), 0.3)
    put(m.ding(1568, 0.6), cut('c5', 5), 0.2)
    put(m.boom(1.4), L('c5', 10), 0.5)

    put(m.buzz(1.5), cut('c6', 1), 0.2)
    put(m.whoosh(0.8), cut('c6', 6), 0.3)
    put(m.ding(1046, 0.9), L('c6', 11), 0.3)

    put(m.whoosh(1.0), cut('c7', 2), 0.35)
    put(m.popfx(), cut('c7', 8) + 0.2, 0.3)
    put(m.boom(1.6), L('c7', 12), 0.5)

    for i in range(4):
        put(m.beep(880 if i % 2 else 620, 0.2), L('c8', 0) - 0.2 + i * 0.3, 0.15)
    put(m.boom(1.5), L('c8', 6), 0.6)

    put(m.whoosh(0.7), L('outro', 0), 0.3)
    put(m.ding(1568, 1.0), L('outro', 1), 0.3)