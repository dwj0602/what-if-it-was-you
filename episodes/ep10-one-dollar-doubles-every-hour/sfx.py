# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(4.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.4, 0.5)
    put(m.whoosh(0.9), cut('intro', 1) + 0.6, 0.35)
    put(m.boom(1.4), L('intro', 1), 0.6)

    put(m.clunk(), cut('c1', 3) + 2.0, 0.6)
    put(m.rumble(2.0), cut('c1', 4), 0.25)
    put(m.popfx(), cut('c1', 6) + 0.1, 0.45)
    put(m.whoosh(0.6), cut('c1', 9), 0.3)

    for i in range(2):
        put(m.buzz(0.35), L('c2', 0) + 0.2 + i * 0.6, 0.3)
    put(m.whoosh(0.5), cut('c2', 1) + 1.4, 0.3)
    put(m.boom(1.4), L('c2', 9), 0.55)

    put(m.whoosh(0.8), cut('c3', 1), 0.3)
    put(m.clunk(), cut('c3', 4) + 0.4, 0.55)
    put(m.rumble(2.5), cut('c3', 8), 0.25)

    for i in range(3):
        put(m.popfx(), cut('c4', 3) + 0.4 + i * 0.4, 0.3)
    put(m.boom(0.8), cut('c4', 6), 0.3)
    put(m.whoosh(0.7), cut('c4', 9), 0.35)

    put(m.rumble(3.0), L('c5', 0), 0.3)
    put(m.boom(1.0), cut('c5', 4) + 0.2, 0.4)
    put(m.boom(1.6), cut('c5', 9), 0.35)

    put(m.boom(1.0), cut('c6', 0) + 0.35, 0.5)
    put(m.buzz(2.0), cut('c6', 2) + 0.2, 0.25)
    put(m.rumble(2.0), cut('c6', 5), 0.25)

    put(m.whoosh(0.9), cut('c7', 0) + 0.3, 0.35)
    put(m.rumble(3.0), cut('c7', 10), 0.4)

    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.clunk(), cut('c8', 1) + 0.6, 0.55)
    put(m.boom(1.4), L('c8', 7), 0.5)

    put(m.ding(1318, 1.2), L('outro', 0) + 0.3, 0.2)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
