"""Video 1 sound cues. Loaded by engine/mix.py.

L(scene, i) = start time (s) of line i, D(scene, i) = its duration.
Chapter whooshes/booms, the title boom and fact-card dings are automatic; these are the extras.
Serious tone: no drive beat, and the plucked arpeggio only plays under the title and the close.
"""

ARP_QUIET = ('c1', 0)


def cues(m):
    L, D, put = m.L, m.D, m.put

    # open: radio through the wall, the phone call, the price
    put(m.crackle(D('open', 1) + 1.5), L('open', 1), 0.8)
    for k in range(3):
        put(m.buzz(0.4), L('open', 3) + k * 1.2, 0.6)
    put(m.boom(1.2), L('open', 5), 0.7)

    # c1: engine hum, the stop, doors
    put(m.rumble(D('c1', 0) + D('c1', 1) + 1.0), L('c1', 0) - 0.3, 0.35)
    put(m.clunk(), L('c1', 3) + D('c1', 3) * 0.8, 0.7)
    put(m.clunk(), L('c1', 6) + 0.2, 0.6)
    put(m.ding(1175, 2.0), L('c1', 10) + D('c1', 10) * 0.5, 0.6)

    # c2: the ride, the turns, the phone, the gate
    put(m.rumble(D('c2', 0) + 1.2), L('c2', 0) - 0.2, 0.3)
    for k in range(3):
        put(m.popfx(), L('c2', 1) + D('c2', 1) * (0.15 + 0.2 * k), 0.6)
    for k in range(3):
        put(m.popfx(), L('c2', 3) + D('c2', 3) * (0.05 + 0.33 * k), 0.5)
    put(m.clunk(), L('c2', 6) + 0.5, 0.6)
    put(m.rumble(2.4), L('c2', 10) + 0.5, 0.35)
    put(m.clunk(), L('c2', 10) + 2.9, 0.9)

    # c3: the rules stamped, the radio, not on record
    put(m.clunk(), L('c3', 2) + D('c3', 2) * 0.3, 0.7)
    put(m.clunk(), L('c3', 2) + D('c3', 2) * 0.68, 0.7)
    put(m.crackle(D('c3', 4) + 1.0), L('c3', 4), 0.7)
    put(m.clunk(), L('c3', 10) + 0.3, 0.9)

    # c4: the phone rings, the clock runs
    for k in range(3):
        put(m.buzz(0.45), L('c4', 0) + k * 1.1, 0.6)
    for k in range(4):
        put(m.beep(660, 0.12), L('c4', 4) + k * 0.5, 0.5)
    for k in range(3):
        put(m.popfx(), L('c4', 6) + 0.4 + k * D('c4', 6) * 0.28, 0.5)

    # c5: the door, the question, proof of life
    put(m.clunk(), L('c5', 0) + 0.2, 0.7)
    put(m.clunk(), L('c5', 2) + 0.3, 0.9)
    put(m.clunk(), L('c5', 4) + D('c5', 4) * 0.95, 0.6)

    # c6: moved at night, the radio goes quiet
    put(m.clunk(), L('c6', 3) + D('c6', 3) * 0.7, 0.6)
    put(m.rumble(2.8), L('c6', 4), 0.35)
    put(m.crackle(2.0), L('c6', 4) + 1.6, 0.6)
    put(m.crackle(1.0), L('c6', 10), 0.5)

    # c7: the deal, the drive, the count, the call
    put(m.clunk(), L('c7', 0) + D('c7', 0) * 0.5, 0.9)
    put(m.rumble(D('c7', 2) + D('c7', 3) + 1.0), L('c7', 2), 0.35)
    put(m.clunk(), L('c7', 4) + 0.1, 0.6)
    put(m.beep(440, 0.5), L('c7', 8) + 0.1, 0.35)
    put(m.ding(1568, 2.4), L('c7', 9) + 0.2, 0.5)

    # c8: the slam that makes you flinch, prison bars
    put(m.clunk(), L('c8', 1) + 0.4, 1.0)
    put(m.clunk(), L('c8', 6) + 0.1, 0.7)
    put(m.boom(1.0), L('c8', 7) + 0.2, 0.5)

    # close
    put(m.popfx(), L('close', 1), 0.6)
    put(m.popfx(), L('close', 2) + 0.8, 0.6)
