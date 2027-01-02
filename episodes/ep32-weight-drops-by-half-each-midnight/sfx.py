# FILE: sfx.py
# Episode 32 sound cues. Loaded by engine/mix.py.

def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12

    # Intro action cue
    put(m.rumble(3.0), 0.0, 0.4)
    put(m.boom(1.2), 1.5, 0.6)

    # c1
    put(m.whoosh(0.8), cut('c1', 1), 0.3)
    put(m.popfx(), cut('c1', 4), 0.4)
    put(m.ding(1200, 0.5), cut('c1', 8), 0.3)

    # c2
    put(m.whoosh(0.9), cut('c2', 2), 0.3)
    put(m.clunk(), cut('c2', 6), 0.4)

    # c3
    put(m.popfx(), cut('c3', 3), 0.35)
    put(m.rumble(1.5), cut('c3', 7), 0.3)

    # c4
    put(m.whoosh(0.7), cut('c4', 2), 0.3)
    put(m.boom(1.0), cut('c4', 8), 0.5)

    # c5
    put(m.rumble(2.0), cut('c5', 1), 0.3)
    put(m.ding(1400, 0.6), cut('c5', 6), 0.3)

    # c6
    put(m.whoosh(1.0), cut('c6', 2), 0.35)
    put(m.popfx(), cut('c6', 9), 0.3)

    # c7
    put(m.rumble(2.5), cut('c7', 4), 0.4)
    put(m.ding(1600, 0.8), cut('c7', 10), 0.3)

    # c8 (Door / choice)
    for i in range(4):
        put(m.beep(880, 0.2), L('c8', 0) + i * 1.0, 0.2)
    put(m.boom(1.4), L('c8', 8), 0.6)

    # outro
    put(m.whoosh(0.8), cut('outro', 0), 0.3)
    put(m.ding(1800, 1.0), L('outro', 1), 0.3)
