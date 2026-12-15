"""Video 4 sound cues. Loaded by engine/mix.py.

Serious tone: no party music cues, no drinking sounds, nothing that makes the night sound fun. The music upstairs
is a low rumble; phones buzz; stamps land; the 911 call gets silence around it and a single ring.
"""

ARP_QUIET = ('c7', 0)


def STOPS(L, D):
    return [(L('c5', 5) + D('c5', 5) - 0.4, L('c5', 7) + 0.1),      # the guess, then 122
            (L('c7', 9) - 0.2, L('c7', 10) + D('c7', 10) + 0.3),    # "What do you do?" / "You press call."
            (L('c6', 10) - 0.2, L('c6', 10) + D('c6', 10) + 0.4)]   # you start counting


def DRIVE(L, D):
    return [(L('c8', 0), L('c8', 2) + D('c8', 2))]                 # sirens, the house empties, the ambulance


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # open: music through the ceiling, the dial pad, FINISHED, the rewind
    put(m.rumble(5.0), 0.0, 0.3)
    for i in range(3):
        put(m.beep(700 + i * 120, 0.09), cut('open', 2) + 0.4 + i * 0.25, 0.25)
    put(m.clunk(), cut('open', 4) + 1.6, 0.7)
    put(m.whoosh(1.2, 1.3), cut('open', 6), 0.55)

    # c1: the bid card, the A BID stamp, the week tiles, the rule text
    put(m.whoosh(0.6), cut('c1', 3), 0.4)
    put(m.clunk(), cut('c1', 3) + (L('c1', 4) - L('c1', 3)) + 0.2, 0.6)
    for i in range(8):
        put(m.popfx(), cut('c1', 8) + 0.6 + i * 0.2, 0.18)
    put(m.buzz(0.4), cut('c1', 9) + 0.2, 0.35)

    # c2: 2:14 AM buzz, the run, lights on, START OVER
    for i in range(2):
        put(m.buzz(0.35), L('c2', 0) + 0.3 + i * 0.7, 0.35)
    put(m.whoosh(0.8), cut('c2', 2), 0.35)
    put(m.boom(1.0), cut('c2', 4), 0.5)
    put(m.clunk(), cut('c2', 5) + 1.6, 0.7)

    # c3: notifications all night, the grades drop, dissonance, the cups line up
    for i in range(4):
        put(m.buzz(0.25), cut('c3', 2) + 0.2 + i * 0.55, 0.3)
    put(m.whoosh(0.5), cut('c3', 3) + 0.3, 0.3)
    put(m.buzz(0.6), cut('c3', 4) + 0.1, 0.3)
    for i in range(12):
        put(m.popfx(), cut('c3', 10) + 0.1 + i * 0.12, 0.12)

    # c4: the ranking, the spotlight, "Again", 1 in 8
    put(m.whoosh(0.6), cut('c4', 2), 0.35)
    put(m.rumble(1.6), cut('c4', 5), 0.25)
    put(m.boom(1.2), cut('c4', 7), 0.5)
    put(m.popfx(), cut('c4', 8) + 0.6, 0.3)

    # c5: missed calls, the guess beeps, the counter, the calendar
    for i in range(3):
        put(m.buzz(0.3), L('c5', 0) + 0.2 + i * 0.4, 0.3)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c5', 5) + 1.0 + i * 1.0, 0.3)
    put(m.boom(1.4), L('c5', 7), 0.55)
    put(m.clunk(), cut('c5', 10) + 0.4, 0.5)

    # c6: bass through the floor, the carry, "sleep it off" echoes, the counting starts
    put(m.rumble(3.0), L('c6', 0), 0.35)
    put(m.rumble(2.0), cut('c6', 6), 0.3)
    put(m.whoosh(0.9, 0.7), cut('c6', 8), 0.35)
    put(m.beep(440, 0.1), cut('c6', 10) + 0.5, 0.25)

    # c7: the breath count, the checklist, THEO!, the choice, the call
    for i in range(4):
        put(m.beep(520, 0.06), L('c7', 0) + 0.3 + i * 0.9, 0.2)
    for i in range(3):
        put(m.popfx(), cut('c7', 2) + 0.3 + i * 0.5, 0.25)
    put(m.boom(0.8), cut('c7', 3), 0.35)
    put(m.whoosh(0.7), cut('c7', 9), 0.35)
    put(m.ding(1046, 1.4), L('c7', 11), 0.35)

    # c8: sirens (rumble + beeps), the doctor, the law stamp, the report row
    put(m.rumble(2.5), L('c8', 0), 0.35)
    for i in range(6):
        put(m.beep(880 if i % 2 else 660, 0.2), L('c8', 0) + i * 0.4, 0.15)
    put(m.whoosh(0.8), cut('c8', 4) + 1.3, 0.3)
    put(m.clunk(), cut('c8', 8) + 0.8, 0.6)
    put(m.popfx(), cut('c8', 9) + 0.9, 0.35)

    # c9: REVOKED, the PLEA stamps, the phone that connects
    put(m.clunk(), cut('c9', 1) + 1.0, 0.7)
    for i in range(3):
        put(m.clunk(), cut('c9', 3) + 0.3 + i * 0.5, 0.4)
    put(m.ding(1318, 1.2), cut('c9', 8) + 1.2, 0.3)

    # close
    put(m.whoosh(0.8), cut('close', 2), 0.35)
