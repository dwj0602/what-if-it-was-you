# FILE: sfx.py
def cues(m):
    L, put = m.L, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(3.0), 0.0, 0.3)
    put(m.whoosh(0.9), cut('intro', 1), 0.4)

    for sid in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']:
        put(m.whoosh(0.7), cut(sid, 0), 0.3)
        put(m.popfx(), cut(sid, 5) + 0.2, 0.4)
        put(m.boom(1.0), cut(sid, 10), 0.5)

    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.4), L('c8', 7), 0.5)

    put(m.ding(1318, 1.2), L('outro', 0) + 0.3, 0.2)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
