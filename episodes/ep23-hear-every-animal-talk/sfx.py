# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(4.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 0) + 0.4, 0.5)
    put(m.boom(1.4), L('intro', 1), 0.6)

    for sid in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']:
        put(m.rumble(2.0), L(sid, 0), 0.25)
        put(m.popfx(), cut(sid, 3) + 0.1, 0.45)
        put(m.whoosh(0.6), cut(sid, 8), 0.3)
        put(m.ding(1200, 0.3), L(sid, 5), 0.4)

    put(m.whoosh(0.9), cut('c7', 0) + 0.3, 0.35)
    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c7', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.4), L('c7', 1), 0.5)

    put(m.ding(1318, 1.2), L('outro', 0) + 0.3, 0.2)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
