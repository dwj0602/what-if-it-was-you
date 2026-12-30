# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.4), L('intro', 1), 0.6)

    # Chapters c1 through c7
    for sid in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']:
        put(m.whoosh(0.8), cut(sid, 0), 0.3)
        put(m.popfx(), cut(sid, 3) + 0.2, 0.4)
        put(m.boom(1.0), cut(sid, 7), 0.5)
        put(m.ding(1200, 0.5), cut(sid, 10), 0.3)

    # Door (c8)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.2), L('c8', 0) + i * 0.5, 0.15)
    put(m.boom(1.4), L('c8', 4), 0.5)

    # Outro
    put(m.whoosh(0.8), cut('outro', 0), 0.35)
    put(m.ding(1568, 1.0), L('outro', 1) + 0.4, 0.2)
