# FILE: sfx.py
def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro: Rumble & explosive growth pop
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.popfx(), cut('intro', 1) + 0.2, 0.5)
    put(m.boom(1.2), L('intro', 1), 0.6)

    # c1: subtle start clicks
    put(m.clunk(), cut('c1', 2) + 0.5, 0.4)
    put(m.popfx(), cut('c1', 6), 0.3)
    put(m.whoosh(0.6), cut('c1', 10), 0.3)

    # c2: ripple and acceleration
    put(m.buzz(0.4), L('c2', 0) + 0.2, 0.3)
    put(m.whoosh(0.8), cut('c2', 5), 0.35)
    put(m.ding(1046, 0.8), L('c2', 12), 0.4)

    # c3: breaking tracks
    put(m.whoosh(0.8), cut('c3', 2), 0.3)
    put(m.boom(0.9), L('c3', 6), 0.4)
    put(m.popfx(), cut('c3', 10), 0.3)

    # c4: reading library multiplier
    put(m.popfx(), cut('c4', 3), 0.3)
    put(m.whoosh(0.9), cut('c4', 7), 0.35)
    put(m.ding(1318, 1.0), L('c4', 12), 0.4)

    # c5: brain trick cognition test
    put(m.rumble(2.0), L('c5', 0), 0.3)
    for i in range(3):
        put(m.beep(880, 0.1), cut('c5', 3) + i * 0.4, 0.2)
    put(m.ding(1568, 1.2), L('c5', 12), 0.5)

    # c6: vertical wall escalation
    put(m.boom(1.0), cut('c6', 1), 0.4)
    put(m.whoosh(1.2), cut('c6', 6), 0.35)
    put(m.clunk(), cut('c6', 11), 0.4)

    # c7: final stretch compounding
    put(m.whoosh(1.0), cut('c7', 2), 0.3)
    put(m.popfx(), cut('c7', 8), 0.3)
    put(m.rumble(2.5), L('c7', 12), 0.4)

    # c8: 38x peak choice door
    for i in range(4):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c8', 0) + i * 0.4, 0.15)
    put(m.boom(1.4), L('c8', 11), 0.5)

    # outro bridge
    put(m.ding(1568, 1.0), L('outro', 0), 0.3)
    put(m.whoosh(0.8), cut('outro', 1), 0.35)
