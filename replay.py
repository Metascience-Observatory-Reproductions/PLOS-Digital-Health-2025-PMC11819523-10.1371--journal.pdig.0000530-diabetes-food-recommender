"""Regenerate both supplementary datasets of PMC11819523 from random.seed(42).

Paper: "Diabetes-focused food recommender system (DFRS) to enabling digital health",
PLOS Digital Health 2025, e0000530.  https://doi.org/10.1371/journal.pdig.0000530

One Python program, seeded once with random.seed(42), draws in this order:
  S2 File (pdig.0000530.s002.csv, transcribed in s2_file.csv): 2,540 foods x 6 nutrient columns,
      each column `round(random.uniform(lo, hi), 2)` for 2,540 foods, in column order.
  S1 File (pdig.0000530.s001.csv, transcribed in s1_file.csv): 1,000 patients x 7 columns, each
      column drawn for all 1,000 patients before the next one, in column order:
      Age         random.randint(18, 85)
      Gender      random.choice(["Male", "Female"])
      BMI         round(random.uniform(18.5, 40), 1)
      Health_Condition, HbA1c_%, Dietary_Preferences, Allergies  (see RECIPE below)
Food_ID (F0001...) and Patient_ID (P0001...) are sequential and take no draws.

Needs only the Python standard library (random, csv).  Run:  python replay.py
It writes compare.csv (published, generated, diff for every value) and exits non-zero unless every
value reproduces: numbers equal at the printed precision, labels equal as text.
"""

import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

N_FOOD, N_PAT = 2540, 1000

# S2 columns in file order: (name, low, high); value = round(uniform(low, high), 2)
FOOD = [("Calories_kcal", 50, 900), ("Carbohydrates_g", 0, 100), ("Proteins_g", 0, 50),
        ("Fats_g", 0, 70), ("Fiber_g", 0, 15), ("Sugars_g", 0, 40)]

# S1 columns in file order.  The label lists are the list orders that map the stream's index
# sequence onto the published labels; each is one fixed mapping that holds for all 1,000 rows.
CONDITIONS = ["Type 1 Diabetes", "Type 2 Diabetes", "Prediabetes", "Healthy"]
DIETS = ["Low-carb", "Vegan", "Vegetarian", "Balanced", "Keto"]
ALLERGIES = ["None", "Peanuts", "Dairy", "Gluten", "Seafood", "Soy"]


class CountingRandom(random.Random):
    """random.Random that counts the 32-bit words taken from the Mersenne Twister."""
    words = 0

    def random(self):
        self.words += 2
        return super().random()

    def getrandbits(self, k):
        self.words += 1
        return super().getrandbits(k)


rng = CountingRandom(42)          # random.seed(42)
generated = {}                    # (file, column) -> list of exact generated values
blocks = []                       # (file, column, first word, last word)


def draw(file, column, fn, n):
    start = rng.words
    generated[(file, column)] = [fn() for _ in range(n)]
    blocks.append((file, column, start, rng.words - 1))


for name, lo, hi in FOOD:
    draw("S2", name, lambda lo=lo, hi=hi: rng.uniform(lo, hi), N_FOOD)
draw("S1", "Age", lambda: rng.randint(18, 85), N_PAT)
draw("S1", "Gender", lambda: rng.choice(["Male", "Female"]), N_PAT)
draw("S1", "BMI", lambda: rng.uniform(18.5, 40), N_PAT)
draw("S1", "Health_Condition", lambda: rng.choice(CONDITIONS), N_PAT)
draw("S1", "HbA1c_%", lambda: rng.uniform(4.5, 12), N_PAT)
draw("S1", "Dietary_Preferences", lambda: rng.choice(DIETS), N_PAT)
draw("S1", "Allergies", lambda: rng.choice(ALLERGIES), N_PAT)

# --- compare with the published values ---------------------------------------------------
NUMERIC = {"Age": 0, "BMI": 1, "HbA1c_%": 1}
NUMERIC.update({name: 2 for name, _, _ in FOOD})   # decimals printed

published = {"S2": list(csv.DictReader(open(HERE / "s2_file.csv", encoding="utf-8"))),
             "S1": list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))}
ID_COL = {"S2": ("Food_ID", "F"), "S1": ("Patient_ID", "P")}

out, tally, failures = [], {}, []
for (file, column), values in generated.items():
    rows = published[file]
    idcol, prefix = ID_COL[file]
    ok_n = 0
    for i, (r, g) in enumerate(zip(rows, values)):
        pub = r[column]
        if column in NUMERIC:
            ok = round(g, NUMERIC[column]) == float(pub)
            d = float(pub) - g
            diff = "0" if d == 0 else f"{d:.2e}"
            gen = repr(g)      # exact output, before rounding
        else:
            ok = g == pub
            diff, gen = "", g
        ok_n += ok
        if not ok:
            failures.append((file, column, r[idcol], pub, gen))
        out.append({"file": file, "id": r[idcol], "column": column, "published": pub,
                    "generated": gen, "diff": diff})
    tally[(file, column)] = (ok_n, len(rows))

# identifiers are sequential
for file, rows in published.items():
    idcol, prefix = ID_COL[file]
    ids_ok = [r[idcol] for r in rows] == [f"{prefix}{i:04d}" for i in range(1, len(rows) + 1)]
    tally[(file, idcol)] = (len(rows) if ids_ok else 0, len(rows))

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["file", "id", "column", "published", "generated", "diff"])
    w.writeheader()
    w.writerows(out)

print("stream blocks (32-bit words taken from the Mersenne Twister, from random.seed(42)):")
for file, column, a, b in blocks:
    print(f"  {file} {column:<20} words {a:>6}-{b:<6} {tally[(file, column)][0]} of {tally[(file, column)][1]}")
print()
for file in ("S2", "S1"):
    ok = sum(v[0] for k, v in tally.items() if k[0] == file and k[1] not in ("Food_ID", "Patient_ID"))
    n = sum(v[1] for k, v in tally.items() if k[0] == file and k[1] not in ("Food_ID", "Patient_ID"))
    idk = [k for k in tally if k[0] == file and k[1] in ("Food_ID", "Patient_ID")][0]
    print(f"{file}: {ok} of {n} values reproduced; {idk[1]} sequential: {tally[idk][0]} of {tally[idk][1]}")
total_ok = sum(v[0] for v in tally.values())
total = sum(v[1] for v in tally.values())
print(f"\n{total_ok} of {total} cells reproduced (S2 and S1 values and identifiers).")
for f_ in failures[:10]:
    print("MISMATCH", f_)
sys.exit(0 if total_ok == total else 1)
