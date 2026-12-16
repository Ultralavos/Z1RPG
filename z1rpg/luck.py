"""Luck (owner 2026-12-16): a hidden stat - not on the HUD, only in the spoiler.

  start       a new file: the seed's roll of 1-5
  level up    + the seed's 0 or 1 for that level (levels 2-30; stats' GAIN)
  trades      + 1 for each quest item traded (z1rpg.trade)
  the letter  + LETTER_LUCK while held ($0666 bit 0: gone once shown to the potion shop's woman); not saved in LUCK
  critical    a sword's stab or a rod's stab (not beams, shots, arrows, bombs) does double damage (at most 255) when a
              random byte is below the luck x 2.5 - about 1% a point (z1rpg.enemies' CRIT); the blood sword heals
              10% of the doubled hit
  drops       each drop class's chance (bank 4 $B03E: A $50, B $98, C $68, D $68 of 256) + the luck x DROP_PER_LUCK
              (z1rpg.enemies' LUCKD)
No old man gives luck.
"""
LUCK, LUCK_S = 0x650E, 0x650F           # (save RAM, free past the helpers) working; its saved copy (z1rpg.save)
LTMP, LTMP2 = 0x6510, 0x6511            # (save RAM) scratch
LETTER_LUCK = 10
DROP_PER_LUCK = 2                       # (a power of 2) the drop chance's 256ths for each point of luck


def roll(rng) -> dict:
    return {"start": rng.randint(1, 5), "gains": [rng.randint(0, 1) for _ in range(29)]}
