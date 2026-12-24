# FILE: sfx.py
"""Episode 14 sound cues: IQ increase escalation."""

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.4), L('intro', 1), 0.6)

    # c1
    put(m.clunk(), cut('c1', 3) + 1.0, 0.5)
    put(m.popfx(), cut('c1', 6), 0.4)
    put(m.whoosh(0.6), cut('c1', 9), 0.3)

    # c2
    put(m.whoosh(0.5), cut('c2', 1), 0.3)
    put(m.beep(1200, 0.05), cut('c2', 3), 0.2)
    put(m.boom(1.2), L('c2', 8), 0.5)

    # c3
    put(m.whoosh(0.8), cut('c3', 2), 0.3)
    put(m.popfx(), cut('c3', 6), 0.3)
    put(m.ding(1568, 0.4), L('c3', 10), 0.3)

    # c4
    put(m.rumble(2.0), cut('c4', 2), 0.3)
    put(m.boom(0.9), cut('c4', 7), 0.4)
    put(m.ding(1318, 0.5), L('c4', 12), 0.3)

    # c5
    put(m.buzz(0.4), L('c5', 1), 0.3)
    put(m.whoosh(0.9), cut('c5', 5), 0.3)
    put(m.boom(1.5), L('c5', 10), 0.5)

    # c6
    put(m.boom(1.0), cut('c6', 0), 0.5)
    for i in range(5):
        put(m.popfx(), cut('c6', 4) + i * 0.1, 0.1)
    put(m.ding(1760, 0.8), L('c6', 12), 0.4)

    # c7 (door)
    for i in range(6):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c7', 0) + i * 1.0, 0.2)
    put(m.boom(1.6), L('c7', 0) + 7.5, 0.6)

    # Outro
    put(m.whoosh(0.8), 0.0, 0.4)
    put(m.ding(1568, 1.0), 2.0, 0.3)
