"""Consistency checks on the two supplementary files of PMC11819523 (no generator needed).

1. Columns present in the files vs the columns the paper describes.
2. S2: nutrient columns are flat across their range, with bounds that are round numbers.
3. S2: values are unrelated to each other (calories vs macronutrients, sugars vs carbohydrates).
4. S1: every column is flat across its range and unrelated to the others.
5. S1: the file is described as patients "with diabetes"; HbA1c by health condition.
6. The paper's Tables 1-3 cannot be recomputed from either file.

Run:  python checks.py      (needs only numpy)
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
s2 = list(csv.DictReader(open(HERE / "s2_file.csv", encoding="utf-8")))
s1 = list(csv.DictReader(open(HERE / "s1_file.csv", encoding="utf-8")))


def num(rows, c):
    return np.array([float(r[c]) for r in rows])


FOOD = ["Calories_kcal", "Carbohydrates_g", "Proteins_g", "Fats_g", "Fiber_g", "Sugars_g"]
cal, carb, prot, fat, fib, sug = (num(s2, c) for c in FOOD)

print("1. Columns in the files vs the paper's description")
print(f"   S2 File: {len(s2)} rows, columns {list(s2[0])}")
print("   paper: 'nutrient profiles of 2,540 foods'; Methods: 'macronutrients, micronutrients,")
print("   serving sizes, and dietary attributes'. The file has no food name, micronutrient,")
print("   serving size or dietary attribute column.")
print(f"   S1 File: {len(s1)} rows, {len(s1[0])} columns {list(s1[0])}")
print("   paper: 'thirty demographic, medical, and clinical characteristics'.")

print("\n2. S2: each column against its range (decile counts, 254 expected per decile)")
for c, v, (lo, hi) in zip(FOOD, (cal, carb, prot, fat, fib, sug),
                          [(50, 900), (0, 100), (0, 50), (0, 70), (0, 15), (0, 40)]):
    counts = np.histogram(v, bins=10, range=(lo, hi))[0]
    print(f"   {c:<16} min {v.min():>7.2f} max {v.max():>7.2f}  in [{lo}, {hi}]: "
          f"{bool((v >= lo).all() and (v <= hi).all())}  deciles {counts.min()}-{counts.max()}")

print("\n3. S2: relations between columns")
atwater = 4 * carb + 4 * prot + 9 * fat
print(f"   corr(Calories_kcal, 4C+4P+9F) = {np.corrcoef(cal, atwater)[0, 1]:+.3f}; "
      f"within 10% of it: {int((abs(atwater - cal) / cal < 0.1).sum())} of {len(cal)} rows")
M = np.corrcoef(np.vstack([cal, carb, prot, fat, fib, sug]))
off = np.abs(M[np.triu_indices(6, 1)])
print(f"   largest |correlation| between any two of the six columns: {off.max():.3f}")
print(f"   Sugars_g > Carbohydrates_g: {int((sug > carb).sum())} rows; "
      f"Fiber_g > Carbohydrates_g: {int((fib > carb).sum())}; "
      f"Sugars_g + Fiber_g > Carbohydrates_g: {int((sug + fib > carb).sum())}")
print(f"   Carbohydrates_g + Proteins_g + Fats_g > 100 g: {int((carb + prot + fat > 100).sum())} rows "
      f"(the file does not say what quantity of food the values refer to)")
print(f"   rows with Calories_kcal < 100 and Fats_g > 20: {int(((cal < 100) & (fat > 20)).sum())}")

print("\n4. S1: each numeric column against its range, and between columns")
age, bmi, hb = num(s1, "Age"), num(s1, "BMI"), num(s1, "HbA1c_%")
for c, v, (lo, hi) in (("Age", age, (18, 85)), ("BMI", bmi, (18.5, 40)), ("HbA1c_%", hb, (4.5, 12))):
    counts = np.histogram(v, bins=10, range=(lo, hi))[0]
    print(f"   {c:<8} min {v.min():>5} max {v.max():>5}  mean {v.mean():.2f}  deciles {counts.min()}-{counts.max()} "
          f"(100 expected)")
print(f"   corr(Age, BMI) {np.corrcoef(age, bmi)[0, 1]:+.3f}, corr(Age, HbA1c) {np.corrcoef(age, hb)[0, 1]:+.3f}, "
      f"corr(BMI, HbA1c) {np.corrcoef(bmi, hb)[0, 1]:+.3f}")
for c in ("Gender", "Health_Condition", "Dietary_Preferences", "Allergies"):
    vals = {}
    for r in s1:
        vals[r[c]] = vals.get(r[c], 0) + 1
    print(f"   {c:<20} {dict(sorted(vals.items(), key=lambda kv: -kv[1]))}")

print("\n5. S1: health condition vs HbA1c")
for cond in ("Healthy", "Prediabetes", "Type 1 Diabetes", "Type 2 Diabetes"):
    h = np.array([float(r["HbA1c_%"]) for r in s1 if r["Health_Condition"] == cond])
    print(f"   {cond:<16} n {len(h):>3}  HbA1c mean {h.mean():.2f}  min {h.min():.1f}  max {h.max():.1f}  "
          f"share >= 6.5: {np.mean(h >= 6.5):.2f}")
nd = sum(r["Health_Condition"] in ("Healthy", "Prediabetes") for r in s1)
print(f"   rows labelled Healthy or Prediabetes: {nd} of {len(s1)} "
      f"(S1 caption: '1,000 patients with diabetes')")

print("\n6. The paper's tables")
print("   Table 1 reports n = 200 + 200 trial participants (HbA1c reduction 1.2 vs 0.3 etc.);")
print("   Tables 2 and 3 report satisfaction rates and algorithm accuracy. Neither file has a")
print("   group, follow-up HbA1c, satisfaction or model-output column, so none of these can be")
print(f"   recomputed from the files (S1 has {len(s1)} patients, not 400).")
