# FILE: sfx.py
"""Video 29 sound cues. Loaded by engine/mix.py."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    put(m.rumble(4.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.2, 0.5)
    put(m.boom(1.4), L('intro', 1), 0.6)

    for sid in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']:
        put(m.rumble(1.5), L(sid, 0), 0.25)
        put(m.popfx(), cut(sid, min(6, len(m.ls(sid) if hasattr(m, 'ls') else []))))
        put(m.ding(1200, 0.5), cut(sid, 2), 0.3)

    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.clunk(), cut('c8', 1) + 0.6, 0.55)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c8', 5) + 1.0 + i * 1.0, 0.3)
    put(m.boom(1.4), L('c8', 7), 0.5)

    put(m.ding(1318, 1.2), L('outro', 0) + 0.3, 0.2)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
