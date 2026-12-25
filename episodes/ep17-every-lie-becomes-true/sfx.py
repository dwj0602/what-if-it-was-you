# FILE: sfx.py
"""Sound cues for Episode 17: What Happened When Every Small Lie You Told Became Reality."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.4), L('intro', 1), 0.6)

    # C1
    put(m.whoosh(0.8), cut('c1', 1), 0.3)
    put(m.clunk(), cut('c1', 4) + 0.4, 0.5)
    put(m.popfx(), cut('c1', 8) + 0.1, 0.4)
    put(m.ding(1318, 0.8), cut('c1', 12), 0.25)

    # C2
    put(m.buzz(0.35), L('c2', 0) + 0.2, 0.3)
    put(m.whoosh(0.6), cut('c2', 5), 0.35)
    put(m.boom(1.2), L('c2', 10), 0.5)

    # C3
    put(m.popfx(), cut('c3', 2), 0.3)
    put(m.rumble(2.0), cut('c3', 6), 0.3)
    put(m.ding(1568, 1.0), cut('c3', 12), 0.25)

    # C4
    put(m.whoosh(0.9), cut('c4', 3), 0.3)
    put(m.boom(0.9), cut('c4', 8), 0.35)
    put(m.clunk(), cut('c4', 12) + 0.5, 0.4)

    # C5
    put(m.rumble(2.5), L('c5', 0), 0.3)
    put(m.popfx(), cut('c5', 6), 0.35)
    put(m.ding(1046, 1.2), cut('c5', 11), 0.2)

    # C6
    put(m.boom(1.1), cut('c6', 1), 0.4)
    put(m.whoosh(0.7), cut('c6', 7), 0.3)
    put(m.clunk(), cut('c6', 12), 0.35)

    # C7
    put(m.whoosh(1.2), cut('c7', 2), 0.3)
    put(m.popfx(), cut('c7', 8), 0.3)
    put(m.rumble(3.0), cut('c7', 14), 0.4)

    # C8 (Door)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.4), L('c8', 5), 0.5)

    # Outro
    put(m.ding(1568, 1.0), L('outro', 0) + 0.2, 0.2)
