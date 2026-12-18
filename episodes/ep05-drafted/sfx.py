"""Video 5 sound cues. Loaded by engine/mix.py.

Serious tone: no gunfire, no explosions, nothing that makes service sound like an action movie. The lottery machines
hum, balls pop, stamps land, the bunker siren is a two-tone beep and the drill ends in silence.
"""

ARP_QUIET = ('c9', 4)


def STOPS(L, D):
    return [(L('c2', 7) + D('c2', 7) - 0.3, L('c2', 9) + 0.1),      # the guess, then 195
            (L('c4', 9) + D('c4', 9) - 0.2, L('c4', 10) + D('c4', 10) + 0.4),  # "What do you do?" / pen down
            (L('c8', 5) + D('c8', 5) - 0.3, L('c8', 7) + 0.1)]      # the guess, then "About one"


def DRIVE(L, D):
    return [(L('c7', 9), L('c7', 10) + D('c7', 10)),               # the gate, the takeoff
            (L('c8', 0), L('c8', 1))]                               # the siren


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # open: machines hum, the ball pops out, NUMBER 1, the jar, the clock
    put(m.rumble(4.0), 0.0, 0.3)
    put(m.popfx(), cut('open', 3) + 0.4, 0.5)
    put(m.whoosh(0.9), cut('open', 3) + 0.6, 0.35)
    put(m.boom(1.4), L('open', 4), 0.6)
    put(m.whoosh(1.2, 0.8), cut('open', 5), 0.4)
    for i in range(4):
        put(m.beep(880, 0.07), cut('open', 6) + 0.4 + i * 0.5, 0.2)
    put(m.whoosh(1.2, 1.3), cut('open', 8), 0.55)

    # c1: lease keys, SIGNED, the machines, the two balls, the envelope
    put(m.clunk(), cut('c1', 3) + 2.0, 0.6)
    put(m.rumble(2.0), cut('c1', 4), 0.25)
    put(m.popfx(), cut('c1', 6) + 0.1, 0.45)
    put(m.popfx(), cut('c1', 6) + 0.8, 0.35)
    put(m.whoosh(0.6), cut('c1', 9), 0.3)

    # c2: phone buzz, the icons turn red, the registry, radio off, the jar, the guess, 195
    for i in range(2):
        put(m.buzz(0.35), L('c2', 0) + 0.2 + i * 0.6, 0.3)
    put(m.whoosh(0.5), cut('c2', 1) + 1.4, 0.3)
    for i in range(4):
        put(m.beep(1200, 0.05), cut('c2', 2) + 0.3 + i * 0.3, 0.15)
    put(m.clunk(), cut('c2', 3) + 1.3, 0.5)
    put(m.whoosh(1.0, 0.8), cut('c2', 5), 0.35)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c2', 7) + 1.0 + i * 1.0, 0.3)
    put(m.boom(1.4), L('c2', 9), 0.55)

    # c3: the calendar flips, the order, the three tests, the car, GRANDPARENT
    put(m.whoosh(0.8), cut('c3', 1), 0.3)
    put(m.clunk(), cut('c3', 4) + 0.4, 0.55)
    for i in range(3):
        put(m.popfx(), cut('c3', 5) + 0.3 + i * 0.4, 0.3)
    put(m.rumble(2.5), cut('c3', 8), 0.25)
    put(m.popfx(), cut('c3', 9) + 1.3, 0.35)

    # c4: the board, the three tiles, the anger, the choice, the pen
    for i in range(3):
        put(m.popfx(), cut('c4', 3) + 0.4 + i * 0.4, 0.3)
    put(m.boom(0.8), cut('c4', 6), 0.3)
    put(m.whoosh(0.7), cut('c4', 9), 0.35)
    put(m.clunk(), cut('c4', 10) + 0.8, 0.35)

    # c5: the bus, the tests check off, 77%, the oath, 1973, the bag
    put(m.rumble(3.0), L('c5', 0), 0.3)
    for i in range(4):
        put(m.ding(1568, 0.4), cut('c5', 2) + 0.7 + i * 0.4, 0.12)
    put(m.boom(1.0), cut('c5', 4) + 0.2, 0.4)
    put(m.whoosh(0.9, 0.7), cut('c5', 6) + 0.5, 0.3)
    put(m.clunk(), cut('c5', 7) + 0.2, 0.45)
    put(m.boom(1.6), cut('c5', 9), 0.35)
    put(m.whoosh(0.6), cut('c5', 10) + 0.3, 0.3)

    # c6: lights slam on, clippers, the phases, the gas house, mail call, the weeks cross off
    put(m.boom(1.0), cut('c6', 0) + 0.35, 0.5)
    put(m.buzz(2.0), cut('c6', 2) + 0.2, 0.25)
    for i in range(10):
        put(m.popfx(), cut('c6', 3) + 0.2 + i * 0.08, 0.12)
    put(m.rumble(2.0), cut('c6', 5), 0.25)
    put(m.ding(1046, 1.0), cut('c6', 7) + 0.9, 0.25)
    for i in range(3):
        put(m.clunk(), cut('c6', 10) + 0.25 + i * 0.2, 0.3)

    # c7: then/now wipe, the map, 1 in 3, the takeoff
    put(m.whoosh(0.9), cut('c7', 0) + 0.3, 0.35)
    put(m.whoosh(1.6, 0.8), cut('c7', 5) + 0.2, 0.3)
    for i in range(3):
        put(m.popfx(), cut('c7', 7) + 0.2 + i * 0.25, 0.3)
    put(m.rumble(3.0), cut('c7', 10), 0.4)

    # c8: the siren (two-tone beeps), DRILL, the guess, about one, the list
    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.3), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.clunk(), cut('c8', 1) + 0.6, 0.55)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c8', 5) + 1.0 + i * 1.0, 0.3)
    put(m.boom(1.4), L('c8', 7), 0.5)
    put(m.whoosh(0.8), cut('c8', 10) + 0.8, 0.3)

    # c9: arrivals, the months fill, HOME, the envelope, the flip, the last line
    put(m.ding(1318, 1.2), L('c9', 0) + 0.3, 0.2)
    for i in range(6):
        put(m.popfx(), cut('c9', 3) + 0.1 + i * 0.2, 0.12)
    put(m.clunk(), cut('c9', 3) + 1.5, 0.5)
    put(m.whoosh(0.6), cut('c9', 6) + 0.2, 0.3)
    put(m.ding(1568, 1.6), L('c9', 10) + 0.4, 0.2)

    # close
    put(m.whoosh(0.8), cut('close', 2), 0.35)
