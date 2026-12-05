"""Episode 1 sound cues (reference example). Loaded by engine/mix.py.

L(scene, i) = start time (s) of line i in that scene, D(scene, i) = its duration.
Level whooshes/booms, the title boom and fact-card dings are added automatically; only list extras here.
"""


def DRIVE(L, D):
    # kick/hat drive under the two liftoffs
    return [(L('launch', 4), L('launch', 6)), (L('moonfarer', 1), L('moonfarer', 2) + 1.0)]


ARP_QUIET = ('mars', 5)


def cues(m):
    L, D, put = m.L, m.D, m.put
    for i in range(3):
        put(m.popfx(), L('dreamer', 9) + D('dreamer', 9) * i / 3.0)

    put(m.popfx(), L('applicant', 2) + D('applicant', 2) * 0.55 * 0.42)
    put(m.clunk(), L('applicant', 2) + D('applicant', 2) * 0.62 + 0.3, 0.6)
    put(m.clunk(), L('applicant', 6) + D('applicant', 6) * 0.7)
    for k in range(4):
        put(m.buzz(), L('applicant', 9) + k * 0.8)

    put(m.whoosh(1.2, 0.6), L('candidate', 2) - 0.2, 0.7)
    put(m.crackle(D('candidate', 5) + 0.8), L('candidate', 5) - 0.2)
    put(m.popfx(), L('candidate', 6))

    put(m.clunk(), L('launch', 3) - 0.12 + 0.85)
    for i in range(3):
        put(m.beep(880 if i < 2 else 1320), L('launch', 4) + D('launch', 4) * i / 3.0)
    r_end = L('launch', 6) + D('launch', 6) * 0.7
    put(m.rumble(r_end - L('launch', 5) + 0.3), L('launch', 5))

    for t0 in (L('spacewalk', 3), L('spacewalk', 4)):
        put(m.whoosh(0.6, 0.8), t0 - 0.2, 0.5)
    k = 0
    while L('spacewalk', 5) + k * 0.45 < L('spacewalk', 6) - 0.2:
        put(m.whoosh(0.35, 0.9), L('spacewalk', 5) + k * 0.45 - 0.1, 0.35)
        k += 1

    put(m.clunk(), L('year', 0) + D('year', 0) * 0.2, 0.8)
    put(m.clunk(), L('year', 0) + D('year', 0) * 0.65, 0.8)
    put(m.splash(), L('year', 5) - 0.12 + D('year', 5) * 0.6)
    put(m.ding(1175), L('year', 4) + D('year', 4) - 0.3, 0.9)

    put(m.rumble(5.5), L('moonfarer', 1))
    put(m.ding(1318), L('moonfarer', 8))

    put(m.clunk(), L('moonwalker', 7) + 0.25, 0.7)
    put(m.ding(2093, 2.4), L('moonwalker', 7) + 0.3)

    for i in range(3):
        put(m.popfx(), L('mars', 4) + D('mars', 4) * i / 3.0)
    put(m.ding(1760, 2.6), L('mars', 6), 0.9)

    put(m.popfx(), L('close', 1))
    put(m.popfx(), L('close', 2) + 0.8)
