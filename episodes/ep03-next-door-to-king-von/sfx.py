"""Video 3 sound cues. Loaded by engine/mix.py.

Serious tone about a real death: no gunshot sounds anywhere. The Atlanta moment (c7 line 2) is a low rumble
and a silence, never pops. Phones buzz, the wall hums, stamps land, crowds murmur.
"""

ARP_QUIET = ('c7', 0)


def STOPS(L, D):
    return [(L('c3', 7) + D('c3', 7) - 0.6, L('c3', 8) + 0.1),       # the guess, then "First."
            (L('c5', 9) - 0.3, L('c5', 9) + D('c5', 9) + 0.6),      # "What do you say?"
            (L('c7', 2) - 0.2, L('c7', 3) + D('c7', 3) + 0.4)]      # the news itself


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # open: the phone won't stop buzzing; the door; the rewind
    for i in range(5):
        put(m.buzz(0.35), 0.3 + i * 0.9, 0.35)
    put(m.clunk(), cut('open', 1) + 0.3, 0.4)
    put(m.rumble(2.0), cut('open', 4), 0.25)
    put(m.whoosh(1.2, 1.3), cut('open', 6), 0.55)

    # c1: through the wall; NOT GUILTY stamp; the building tiles; the whisper
    put(m.rumble(3.0), L('c1', 0), 0.18)
    put(m.clunk(), cut('c1', 2) + D('c1', 2) * 0.45, 0.8)
    for i in range(6):
        put(m.popfx(), L('c1', 5) + i * 0.22, 0.2)
    put(m.crackle(1.6), cut('c1', 8) + 0.2, 0.3)

    # c2: the song on repeat; phones in the courtyard; the checkpoint; WEEK 1
    for i in range(3):
        put(m.beep(520, 0.12), L('c2', 0) + i * 0.9, 0.25)
    put(m.crackle(1.2), cut('c2', 3) + 0.4, 0.25)
    put(m.rumble(1.6), cut('c2', 5), 0.25)
    put(m.clunk(), cut('c2', 9) + 0.6, 0.7)

    # c3: the TV, the bond counter and OUT, the guess, #1
    put(m.buzz(0.6), cut('c3', 0) + 0.2, 0.25)
    put(m.clunk(), cut('c3', 2) + 1.4, 0.7)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c3', 7) + 1.2 + i * 1.0, 0.35)
    put(m.boom(1.2), L('c3', 8), 0.55)

    # c4: FIRST stamp, cars, squad cars, the move south
    put(m.clunk(), cut('c4', 1) + 0.7, 0.6)
    put(m.rumble(1.8), cut('c4', 2) + 0.2, 0.3)
    put(m.whoosh(0.9), cut('c4', 6) + 0.1, 0.45)

    # c5: SUVs pull in, the crowd, the choice, NO
    for i in range(4):
        put(m.rumble(1.0), cut('c5', 0) + i * 0.45, 0.25)
    put(m.crackle(1.5), cut('c5', 3) + 0.2, 0.3)
    put(m.popfx(), cut('c5', 7) + 0.2, 0.35)
    put(m.popfx(), cut('c5', 8) + 0.3, 0.35)
    put(m.clunk(), cut('c5', 11) + 0.2, 0.8)

    # c6: sirens far away, the bars rise, the album drops, the 7 days
    put(m.rumble(2.5), cut('c6', 1), 0.2)
    put(m.whoosh(0.8), cut('c6', 4) + 0.4, 0.45)
    for i in range(7):
        put(m.beep(440 + i * 40, 0.08), cut('c6', 9) + i * 0.28, 0.25)
    for i in range(3):
        put(m.buzz(0.35), L('c6', 9) + D('c6', 9) - 0.3 + i * 0.5, 0.35)

    # c7: buzzing again; a low rumble and silence for the news; candles
    for i in range(3):
        put(m.buzz(0.35), 0.2 + L('c7', 0) - 1.2 + i * 0.8, 0.3)
    put(m.rumble(2.4), L('c7', 2) + 0.3, 0.3)
    put(m.boom(1.6), L('c7', 3), 0.35)
    put(m.crackle(2.5), cut('c7', 6) + 0.3, 0.2)

    # c8: the file slides in, highlight, NEVER CHARGED, the mural, 22
    put(m.whoosh(0.6), cut('c8', 0), 0.4)
    put(m.clunk(), cut('c8', 4) + 0.3, 0.8)
    put(m.crackle(1.5), cut('c8', 6) + 0.3, 0.25)
    put(m.boom(1.0), L('c8', 10), 0.45)

    # c9: the mural painted over, the 2024 stamp, the gate, the beats
    put(m.whoosh(1.2, 0.6), cut('c9', 1) + 0.2, 0.35)
    put(m.clunk(), cut('c9', 1) + 1.6, 0.5)
    put(m.clunk(), cut('c9', 2) + 0.5, 0.3)
    for i in range(6):
        put(m.beep(330 if i % 2 else 220, 0.08), cut('c9', 7) + 0.4 + i * 0.25, 0.25)
