"""Video 6 sound cues. Loaded by engine/mix.py.

Serious tone: no gunshots, no sirens that glamorize, nothing that makes selling sound exciting. Phones buzz, a pen
scratches, stamps land, the door pounds, and the overdose is silence.
"""

ARP_QUIET = ('c4', 6)


def STOPS(L, D):
    return [(L('c3', 3) + D('c3', 3) - 0.3, L('c3', 4) + 0.1),      # the guess, then 6 out of 10
            (L('c4', 6) - 0.2, L('c4', 6) + D('c4', 6) + 0.3),       # "Jordan doesn't wake up."
            (L('c7', 6) + D('c7', 6) - 0.2, L('c7', 7) + 0.3),       # the choice, then the signature
            (L('c9', 4) + D('c9', 4) - 0.3, L('c9', 5) + 0.1)]       # the guess, then 77%


def DRIVE(L, D):
    return [(L('c6', 0), L('c6', 1) + D('c6', 1)),                   # the door, the agents
            (L('c4', 0), L('c4', 1))]                                 # the 2 AM text


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # open: the phone slides, 2:04 AM, 20 YEARS, MINIMUM, the title
    put(m.whoosh(0.7), 0.4, 0.3)
    put(m.buzz(0.35), cut('open', 1) + 0.2, 0.3)
    put(m.boom(1.4), L('open', 3), 0.55)
    put(m.clunk(), cut('open', 3) + 1.0, 0.5)
    put(m.whoosh(1.2, 1.3), cut('open', 6), 0.5)

    # c1: phone buzzes at the car wash, LATE stamp, the text sends, the new worker
    for i in range(2):
        put(m.buzz(0.3), L('c1', 0) + 0.3 + i * 0.6, 0.3)
    put(m.clunk(), cut('c1', 1) + 0.9, 0.5)
    put(m.whoosh(0.6), cut('c1', 3), 0.3)
    put(m.popfx(), L('c1', 9) + 0.1, 0.4)
    put(m.boom(1.0), cut('c1', 10) + 0.3, 0.3)

    # c2: money, the study, LESS, the replace flicker, RENT: PAID, the pills
    put(m.whoosh(0.5), cut('c2', 0) + 0.3, 0.25)
    put(m.whoosh(0.8), cut('c2', 3), 0.3)
    put(m.clunk(), cut('c2', 5) + 1.5, 0.45)
    put(m.clunk(), cut('c2', 8) + 0.4, 0.35)
    for i in range(3):
        put(m.popfx(), cut('c2', 9) + 0.1 + i * 0.12, 0.2)

    # c3: real = fake, the DEA alert, the guess, the pills turn red, NEITHER DO YOU, 2 AM
    put(m.popfx(), cut('c3', 0) + 1.2, 0.3)
    put(m.whoosh(0.7), cut('c3', 2), 0.3)
    for i in range(6):
        put(m.beep(660, 0.08), cut('c3', 4) + 0.9 + i * 0.12, 0.15)
    put(m.boom(1.2), L('c3', 4), 0.45)
    put(m.whoosh(0.5), cut('c3', 8) + 0.1, 0.35)
    for i in range(3):
        put(m.buzz(0.3), cut('c3', 10) + 0.9 + i * 0.5, 0.3)

    # c4: the text, STOPPED, 2 minutes, sleep, silence, the call, 70,000, the other end
    put(m.buzz(0.4), L('c4', 0) + 0.3, 0.3)
    put(m.clunk(), cut('c4', 2) + 0.7, 0.45)
    put(m.whoosh(0.6), cut('c4', 4), 0.25)
    for i in range(3):
        put(m.beep(440, 0.4), cut('c4', 7) + 0.4 + i * 0.9, 0.18)
    put(m.boom(1.6), L('c4', 8), 0.5)
    put(m.whoosh(0.8), cut('c4', 10), 0.3)

    # c5: Cole calls, missed calls, the rehook, the states light up, evidence, YOU
    for i in range(3):
        put(m.buzz(0.3), L('c5', 0) + 0.2 + i * 0.7, 0.28)
    put(m.rumble(2.0), cut('c5', 3), 0.2)
    put(m.boom(1.2), cut('c5', 6) + 0.2, 0.4)
    for i in range(6):
        put(m.popfx(), cut('c5', 7) + 0.9 + i * 0.15, 0.12)
    put(m.clunk(), cut('c5', 8) + 0.3, 0.4)
    put(m.boom(1.0), cut('c5', 10) + 0.2, 0.4)

    # c6: pounding on the door, the car, the stamp, the counters
    for i in range(6):
        put(m.clunk(), L('c6', 0) + 0.1 + i * 0.4, 0.5)
    put(m.whoosh(0.9), cut('c6', 4), 0.3)
    put(m.clunk(), cut('c6', 7) + 1.4, 0.55)
    put(m.boom(1.2), L('c6', 8) + 0.4, 0.4)
    put(m.whoosh(0.7), cut('c6', 9) + 0.2, 0.25)

    # c7: the deal, the bar, the choice cards, the pen, 12 YEARS, 11 YEARS
    put(m.whoosh(0.7), cut('c7', 0) + 0.2, 0.3)
    put(m.whoosh(0.6), cut('c7', 3) + 1.2, 0.25)
    for i in range(2):
        put(m.popfx(), cut('c7', 6) + 0.1 + i * 0.25, 0.3)
    put(m.boom(1.4), L('c7', 9), 0.4)
    put(m.clunk(), cut('c7', 10) + 0.8, 0.6)

    # c8: count, letters, 87, the shop, the photo
    put(m.clunk(), cut('c8', 0) + 0.3, 0.45)
    for i in range(8):
        put(m.popfx(), cut('c8', 2) + 0.1 + i * 0.17, 0.1)
    put(m.boom(1.2), L('c8', 6), 0.4)
    put(m.clunk(), cut('c8', 8) + 0.5, 0.3)
    put(m.whoosh(0.6), cut('c8', 10) + 0.3, 0.3)

    # c9: the gate, COLLEGE: PAID, the guess, 77%, the doors, the drive home
    put(m.rumble(3.0), L('c9', 0) + 0.4, 0.35)
    put(m.clunk(), cut('c9', 3) + 0.6, 0.4)
    put(m.boom(1.4), L('c9', 5), 0.45)
    for i in range(3):
        put(m.clunk(), cut('c9', 6) + 0.3 + i * 0.3, 0.3)
    put(m.ding(1318, 1.4), L('c9', 9) + 0.4, 0.2)

    # close
    put(m.whoosh(0.8), cut('close', 2), 0.35)
