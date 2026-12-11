"""Video 2 sound cues. Loaded by engine/mix.py.

L(scene, i) = start time (s) of line i, D(scene, i) = its duration.
Chapter whooshes/booms, the title boom and fact-card dings are automatic; these are the extras.
Serious tone: no drive beat, and the plucked arpeggio only plays under the title and the close.
The three pops in the cold open are distant, muffled thumps: heard, never shown.
"""

ARP_QUIET = ('c1', 0)


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731  (the shot cut, like C.cut in scenes.py, in absolute time)

    # open: fireworks far away, streetlights buzzing on, three distant pops
    for t0 in (0.4, 1.6, 2.7):
        put(m.popfx(), t0, 0.35)
        put(m.crackle(0.8), t0 + 0.05, 0.4)
    for i in range(4):
        put(m.buzz(0.25), cut('open', 4) + 0.6 + i * 0.7, 0.25)
    for k in range(3):
        put(m.clunk(), L('open', 5) + D('open', 5) * (0.18 + k * 0.1), 0.55)

    # c1: tape in the wind, the bus, the stamp, the hot streets light up
    put(m.crackle(2.0), L('c1', 0) + 0.3, 0.35)
    put(m.rumble(2.6), cut('c1', 2), 0.3)
    put(m.clunk(), L('c1', 4) + D('c1', 4) * 0.55, 0.8)
    put(m.whoosh(0.9), L('c1', 7) - 0.3, 0.5)

    # c2: re-reading the line, the granola bar, calendar pages
    for i in range(4):
        put(m.popfx(), L('c2', 0) + i * D('c2', 0) / 4.2, 0.4)
    put(m.popfx(), cut('c2', 4) + 1.5, 0.35)
    for i in range(1, 4):
        put(m.popfx(), cut('c2', 8) + i * 1.1, 0.3)

    # c3: the HAZARDOUS stamp, three of four tiles turn red, the letter drops
    put(m.clunk(), cut('c3', 1) + 1.4, 0.8)
    for i in range(3):
        put(m.popfx(), L('c3', 5) + 0.2 + i * 0.25, 0.45)
    put(m.clunk(), cut('c3', 10) + 1.8, 0.5)

    # c4: the envelope, the guess, the reveal, the choice
    put(m.crackle(0.7), 0.5 + L('c4', 0) - 1.5, 0.4)
    for i in range(3):
        put(m.beep(660, 0.1), cut('c4', 5) + 1.0 + i * 1.0, 0.35)
    put(m.boom(1.0), L('c4', 6), 0.5)
    put(m.popfx(), L('c4', 7), 0.4)
    put(m.whoosh(0.8), cut('c4', 10) - 0.2, 0.5)

    # c5: doors shut, the voucher runs out
    for i in range(3):
        put(m.clunk(), cut('c5', 1) + 0.5 + i * 0.5, 0.6)
    put(m.clunk(), cut('c5', 3) + 2.9, 0.8)

    # c6: the network lights up, calls that ring out
    put(m.whoosh(0.9), L('c6', 5) + 0.1, 0.5)
    for i in range(3):
        put(m.buzz(0.4), cut('c6', 10) + 0.3 + i * 0.4, 0.35)

    # c7: candles, the slammed door and the racing heartbeat, the flyer
    put(m.crackle(3.0), 0.3 + L('c7', 0) - 1.5, 0.3)
    slam = L('c7', 5) + D('c7', 5) * 0.25
    put(m.clunk(), slam, 0.8)
    for k in range(5):
        put(m.clunk(), slam + 0.5 + k * 0.38, 0.25)
    put(m.popfx(), cut('c7', 10) + 0.6, 0.35)

    # c8: the reveal, the time card, the callback, police lights
    put(m.boom(1.0), L('c8', 6), 0.5)
    for i in range(0, 6):
        put(m.popfx(), cut('c8', 8) + i / 9.0 * 2, 0.25)
    put(m.ding(1175, 1.6), L('c8', 9), 0.5)
    put(m.rumble(2.0), cut('c8', 10) + 0.2, 0.25)

    # c9: the record stamp, the reveal, cut in half
    put(m.clunk(), cut('c9', 2) + 0.8, 0.6)
    put(m.boom(1.0), L('c9', 6), 0.45)
    put(m.clunk(), cut('c9', 9) + 1.0, 0.6)

    # c10: applause at graduation, the drop, the historic low, the four things
    put(m.crackle(4.0), cut('c10', 1) + 0.2, 0.7)
    put(m.whoosh(0.9), cut('c10', 6) + 0.8, 0.45)
    put(m.ding(1568, 1.6), cut('c10', 8) + 1.0, 0.45)
    d10 = D('c10', 10)
    for f in (0.36, 0.48, 0.58, 0.72):
        put(m.popfx(), L('c10', 10) + d10 * f, 0.4)

    # close: comment button, a capsule drops into the jar
    put(m.popfx(), L('close', 1) + 0.8, 0.4)
    put(m.ding(2093, 1.2), L('close', 2) + 1.2, 0.35)
