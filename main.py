"""Luxury Vanilla Coffee Room Scent Recipe entry.

Writes the recipe text to $MAKEFUN_OUTPUT_DIR/entry.txt, falling back
to /output/entry.txt per the bounty rules. Standard library only.
The dry blend audits to 71 g: coffee 42.3%, rice 21.1%, vanilla 4.2%,
orange peel 8.5%, cardamom 1.4%, cocoa 7.0%, sugar 14.1%, salt 1.4%
(100.0% total), simmered in 750 ml water. Room scent only.
"""

import os
import sys

ENTRY = """Toasted-Rice Vanilla Coffee Simmer (1 pot, 40 min, room only)
750 ml water; 30 g coffee beans, cracked; 15 g dry long-grain rice; 1 vanilla pod (3 g), split, scraped; 6 g dried orange peel; 2 cardamom pods (1 g), bruised; 5 g cocoa; 10 g brown sugar; 1 g salt.
1. Dry-toast rice and beans 3 min on medium heat, stirring, till nutty, not smoking.
2. Add water and all else. Heat to 85-90C, never a rolling boil.
3. Lid ajar, lowest heat, 30 min; top up 100 ml hot water if below 600 ml. Rest 5 min.
Swap: no pod, use 2 g ground vanilla, sugar 8 g.
Aroma: toasted grain under dark coffee, vanilla softening the roast, orange-cardamom lifting the top, cocoa-sugar praline at the base.
Room scent only: never on skin, do not drink, never leave unattended; keep pot and steam from children/pets."""

MAX_CHARS = 800

# Dry blend in grams; audited below so the recipe's arithmetic can
# never drift from the 71 g / 100.0% split quoted in the docstring.
DRY_BLEND_G = {
    "coffee": 30,
    "rice": 15,
    "vanilla": 3,
    "orange peel": 6,
    "cardamom": 1,
    "cocoa": 5,
    "brown sugar": 10,
    "salt": 1,
}


def validate(text):
    if not text.strip():
        raise ValueError("entry must not be empty")
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\r" in text:
        raise ValueError("entry must use LF line endings")
    if any((ord(ch) < 32 and ch != "\n") or ord(ch) == 127 for ch in text):
        raise ValueError("entry must not contain control characters")
    if len(text) > MAX_CHARS:
        raise ValueError("entry exceeds %d characters" % MAX_CHARS)
    for needle in ("vanilla", "coffee", "room only", "never on skin"):
        if needle not in text.lower():
            raise ValueError("entry missing brief element: %s" % needle)
    total = sum(DRY_BLEND_G.values())
    if total != 71:
        raise ValueError("dry blend must total 71 g, got %d" % total)
    shares = [round(grams / total * 100, 1) for grams in DRY_BLEND_G.values()]
    if abs(sum(shares) - 100.0) > 0.05:
        raise ValueError("dry blend shares must close to 100%%: %r" % shares)
    for ingredient, grams in DRY_BLEND_G.items():
        if "%d g" % grams not in text:
            raise ValueError("entry missing %d g of %s" % (grams, ingredient))
    return text


def main():
    validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    final_path = os.path.join(out_dir, "entry.txt")
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, final_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
