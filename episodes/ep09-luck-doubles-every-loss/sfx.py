# FILE: sfx.py
"""Episode 9 sound cues: What If Your Luck Doubled Every Time You Lost."""


def cues(m):
    L, D, put = m.L, m.D, m.put
    cut = lambda sid, i: L(sid, i) - 0.12  # noqa: E731

    # Intro
    put(m.rumble(3.0), 0.0, 0.3)
    put(m.boom(1.2), L('intro', 1), 0.5)

    # Chapters c1 through c7
    for sid in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']:
        put(m.whoosh(0.8), cut(sid, 0), 0.3)
        put(m.popfx(), cut(sid, 3) + 0.2, 0.4)
        put(m.ding(1200, 0.4), cut(sid, 7) + 0.1, 0.25)
        put(m.boom(1.0), cut(sid, 10), 0.4)

    # c8 (Door Choice)
    for i in range(8):
        put(m.beep(880 if i % 2 else 620, 0.25), L('c8', 0) - 0.4 + i * 0.4, 0.14)
    put(m.boom(1.5), L('c8', 5), 0.5)

    # Outro bridge
    put(m.ding(1568, 1.2), L('outro', 0) + 0.2, 0.3)
    put(m.whoosh(0.9), L('outro', 1), 0.35)
