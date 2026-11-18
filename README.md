# Reproducing data in "Diabetes-focused food recommender system (DFRS) to enabling digital health" with a random number generator

**Summary**

- Both supplementary datasets of the paper are reproduced exactly by one Python program seeded once with `random.seed(42)`: the **S2 File** food dataset (2,540 foods x 6 nutrient columns = 15,240 values) and the **S1 File** patient dataset (1,000 patients x 7 columns = 7,000 values), plus the sequential `Food_ID` and `Patient_ID` columns. In all, 25,780 of 25,780 cells.
- The values are plain `random.uniform`, `random.randint` and `random.choice` draws, column by column in file order. The patient dataset continues the stream where the food dataset ends.
- The paper presents S2 as "nutrient profiles of 2,540 foods, compiled from the different authoritative sources including USDA FoodData Central" and S1 as patient records. It does not say any value was generated or simulated.
- The values are flat across their ranges and unrelated to each other, and the files lack columns the paper describes (see Supporting observations).

## Paper

Ahmed E., Oumer M., Hassan M. "Diabetes-focused food recommender system (DFRS) to enabling digital health." *PLOS Digital Health* 2025; 4(2): e0000530, published 12 February 2025.
[doi:10.1371/journal.pdig.0000530](https://doi.org/10.1371/journal.pdig.0000530) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11819523).

## Dataset

The paper's Supporting information describes two CSV files:

- **S2 File** (`pdig.0000530.s002.csv`, transcribed in `s2_file.csv`): "A large scale food dataset containing the nutrient profiles of 2,540 foods, compiled from the different authoritative sources including USDA FoodData Central."
- **S1 File** (`pdig.0000530.s001.csv`, transcribed in `s1_file.csv`): "The information stripped of the patients’ identifiers – thirty demographic, medical, and clinical characteristics relating to 1,000 patients with diabetes."

The Methods (Data collection) say of the food data: "A comprehensive dataset comprising detailed nutritional information for various food items was meticulously curated from authoritative repositories such as the USDA FoodData Central and reputable nutritional databases." Of the patient data they say: "De-identified patient health records were procured from healthcare institutions with stringent adherence to ethical guidelines and regulatory frameworks." The Data Availability statement says: "The datasets used in this study, including the food composition dataset and de-identified patient health records, have been submitted as a Supporting information file."

The files hold 7 columns (`Food_ID` and six nutrients) and 8 columns (`Patient_ID` and seven attributes). The paper's text does not mention simulated, synthetic, hypothetical or randomly generated values for either file. The randomisation it describes concerns the assignment of 400 trial participants to two groups (and, elsewhere, random search for hyperparameters and random sampling for quality review).

## Finding

```python
import random
random.seed(42)
# S2 File: six columns, 2,540 foods each, in file order
for col, lo, hi in [("Calories_kcal", 50, 900), ("Carbohydrates_g", 0, 100), ("Proteins_g", 0, 50),
                    ("Fats_g", 0, 70), ("Fiber_g", 0, 15), ("Sugars_g", 0, 40)]:
    food[col] = [round(random.uniform(lo, hi), 2) for _ in range(2540)]
# S1 File: seven columns, 1,000 patients each, continuing the same stream
age       = [random.randint(18, 85) for _ in range(1000)]
gender    = [random.choice(["Male", "Female"]) for _ in range(1000)]
bmi       = [round(random.uniform(18.5, 40), 1) for _ in range(1000)]
condition = [random.choice(["Type 1 Diabetes", "Type 2 Diabetes", "Prediabetes", "Healthy"]) for _ in range(1000)]
hba1c     = [round(random.uniform(4.5, 12), 1) for _ in range(1000)]
diet      = [random.choice(["Low-carb", "Vegan", "Vegetarian", "Balanced", "Keto"]) for _ in range(1000)]
allergy   = [random.choice(["None", "Peanuts", "Dairy", "Gluten", "Seafood", "Soy"]) for _ in range(1000)]
```

- **S2 File: 15,240 of 15,240 values.** Each nutrient column is a uniform draw on a round range, rounded to 2 decimals. For example Calories_kcal is `50 + 850 u`, which is uniform on 50-900, and Fiber_g is uniform on 0-15. The six columns are consecutive blocks of one stream, in column order.
- **S1 File: 7,000 of 7,000 values.** Age is an integer on 18-85, BMI and HbA1c_% are uniform draws rounded to 1 decimal (18.5-40 and 4.5-12), and the four label columns are choices from short lists. The seven columns are consecutive blocks drawn straight after the food data.
- **Identifiers.** `Food_ID` (F0001-F2540) and `Patient_ID` (P0001-P1000) are sequential and take no draws.
- **One program.** The screen flagged only S2. S1 was found by continuing seed 42 past the food data, which gave every S1 column with no gap and no reseeding.
- **No derived columns.** Every column is a direct draw; none is computed from other columns.

Run `python replay.py` (standard library only). It rewrites `compare.csv` and exits non-zero on any mismatch. Its last lines are:

    S2: 15240 of 15240 values reproduced; Food_ID sequential: 2540 of 2540
    S1: 7000 of 7000 values reproduced; Patient_ID sequential: 1000 of 1000

    25780 of 25780 cells reproduced (S2 and S1 values and identifiers).

## Published vs generated values

First and last foods of S2 (generated values rounded as printed):

<table>
<tr><th rowspan="2">Food_ID</th><th colspan="2">Calories_kcal</th><th colspan="2">Carbohydrates_g</th><th colspan="2">Proteins_g</th><th colspan="2">Fats_g</th><th colspan="2">Fiber_g</th><th colspan="2">Sugars_g</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>F0001</td><td>593.51</td><td>593.51</td><td>12.42</td><td>12.42</td><td>39.25</td><td>39.25</td><td>7.3</td><td>7.3</td><td>9.89</td><td>9.89</td><td>34.85</td><td>34.85</td></tr>
<tr><td>F0002</td><td>71.26</td><td>71.26</td><td>85.77</td><td>85.77</td><td>38.89</td><td>38.89</td><td>38.7</td><td>38.7</td><td>11.74</td><td>11.74</td><td>18.43</td><td>18.43</td></tr>
<tr><td>F0003</td><td>283.77</td><td>283.77</td><td>44.13</td><td>44.13</td><td>45.67</td><td>45.67</td><td>2.24</td><td>2.24</td><td>12.15</td><td>12.15</td><td>34.94</td><td>34.94</td></tr>
<tr><td>F2539</td><td>716.31</td><td>716.31</td><td>30.23</td><td>30.23</td><td>44.74</td><td>44.74</td><td>43.09</td><td>43.09</td><td>2.34</td><td>2.34</td><td>7.22</td><td>7.22</td></tr>
<tr><td>F2540</td><td>440.64</td><td>440.64</td><td>11.22</td><td>11.22</td><td>4.66</td><td>4.66</td><td>25.32</td><td>25.32</td><td>9.39</td><td>9.39</td><td>25.17</td><td>25.17</td></tr>
</table>

First and last patients of S1:

<table>
<tr><th rowspan="2">Patient_ID</th><th colspan="2">Age</th><th colspan="2">Gender</th><th colspan="2">BMI</th><th colspan="2">Health_Condition</th><th colspan="2">HbA1c_%</th><th colspan="2">Dietary_Preferences</th><th colspan="2">Allergies</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>P0001</td><td>59</td><td>59</td><td>Male</td><td>Male</td><td>24.5</td><td>24.5</td><td>Prediabetes</td><td>Prediabetes</td><td>10.5</td><td>10.5</td><td>Vegetarian</td><td>Vegetarian</td><td>Gluten</td><td>Gluten</td></tr>
<tr><td>P0002</td><td>38</td><td>38</td><td>Male</td><td>Male</td><td>29.0</td><td>29.0</td><td>Type 2 Diabetes</td><td>Type 2 Diabetes</td><td>6.4</td><td>6.4</td><td>Low-carb</td><td>Low-carb</td><td>Dairy</td><td>Dairy</td></tr>
<tr><td>P0003</td><td>29</td><td>29</td><td>Female</td><td>Female</td><td>24.5</td><td>24.5</td><td>Type 1 Diabetes</td><td>Type 1 Diabetes</td><td>11.0</td><td>11.0</td><td>Keto</td><td>Keto</td><td>None</td><td>None</td></tr>
<tr><td>P0999</td><td>27</td><td>27</td><td>Female</td><td>Female</td><td>35.6</td><td>35.6</td><td>Type 1 Diabetes</td><td>Type 1 Diabetes</td><td>5.9</td><td>5.9</td><td>Vegan</td><td>Vegan</td><td>Gluten</td><td>Gluten</td></tr>
<tr><td>P1000</td><td>45</td><td>45</td><td>Male</td><td>Male</td><td>21.9</td><td>21.9</td><td>Type 1 Diabetes</td><td>Type 1 Diabetes</td><td>10.3</td><td>10.3</td><td>Vegetarian</td><td>Vegetarian</td><td>Peanuts</td><td>Peanuts</td></tr>
</table>

`compare.csv` has all 22,240 value pairs, with the exact generated value and the difference.

## Supporting observations (`python checks.py`)

1. **Flat ranges with round bounds.** Each S2 column fills its range evenly: ten equal bins hold 207-293 of the 2,540 values each (254 expected), and the extremes are 50.35-899.92 kcal, 0.01-99.96 g carbohydrate, 0.01-49.94 g protein, 0.00-69.96 g fat, 0.01-15.00 g fibre and 0.00-39.96 g sugars. The S1 numeric columns do the same: ages 18-85, BMI 18.5-40.0, HbA1c 4.5-12.0.
2. **Calories do not follow the macronutrients.** The correlation between Calories_kcal and 4 x carbohydrate + 4 x protein + 9 x fat is -0.02. Only 288 of 2,540 rows lie within 10% of it. The largest correlation between any two of the six S2 columns is 0.035.
3. **Sugars exceed total carbohydrate.** Sugars_g is larger than Carbohydrates_g in 522 rows, and Fiber_g is larger in 189 rows. Sugars are part of carbohydrate, whatever quantity of food a row refers to; the file does not say what quantity that is.
4. **The patient attributes are independent.** Correlations between Age, BMI and HbA1c are +0.002, +0.067 and -0.002. HbA1c does not depend on the health condition: the mean is 8.09 for Healthy, 8.12 for Prediabetes, 8.08 for Type 1 and 8.29 for Type 2, and every group spans 4.5-12.0.
5. **Not all patients have diabetes.** 485 of the 1,000 rows are labelled Healthy or Prediabetes, although the S1 caption speaks of "1,000 patients with diabetes".
6. **The files lack columns the paper describes.** S2 has no food names, micronutrients, serving sizes or dietary attributes, although the Methods say "Each entry included information on macronutrients, micronutrients, serving sizes, and dietary attributes". S1 has 8 columns, not "thirty".

## Not explained

- **The paper's results cannot be tied to the files.** Table 1 reports 200 + 200 trial participants (HbA1c reduction 1.2 vs 0.3, p < 0.001). S1 has 1,000 patients and no group, follow-up or outcome column. The Methods say "total of 1,000 patient records were gathered", separately from the 400-participant trial. Tables 2 and 3 (satisfaction rates, algorithm accuracy) have no counterpart in either file. No summary statistic could be recomputed.
- **Label order.** The index sequences of the four S1 label columns are reproduced in all 1,000 rows. The mapping from index to label (the list orders in the recipe) was read off the data, one fixed mapping per column. The orders shown are therefore consistent with the data, not independently known.
- **Origin of the values.** The match shows that the published numbers equal this generator's output. It does not show whether the files were meant as illustrative or placeholder data, an undisclosed stand-in for real records, or something else. The paper names no software for data preparation (no hit for Python, pandas or scikit-learn in its text).

## Open checks

- `replay.py` was run on Python 3.13 only; other Python versions were not tried.
- The Ethical statement section contains a template sentence: "The study followed ethical guidelines established by [insert name of ethics board or committee], which approved the research protocol." Earlier in the same section it names the Wollo University Institutional Review Board and an approval number. Whether the patient records exist elsewhere is not known to us.
- No earlier version (preprint, thesis) was found by a web search.

## Technical notes

- Python's `random.seed(42)` seeds the Mersenne Twister with `init_by_array([42])`, which differs from NumPy's `np.random.seed(42)`. `random.random()` consumes two 32-bit words; `randint` and `choice` consume one word per attempt with rejection sampling. The word range of every block is printed by `replay.py`: the six S2 blocks take words 0-30,479 (5,080 each), S1 Age takes 30,480-32,410, Gender 32,411-34,463, BMI starts at word 34,464 (stream position 17,232 in `random()` units), and Allergies ends at word 43,352.
- The screen's index holds 16,000 values of each seed's stream (`raw_length` in `screen/s1_screen.json`), so a whole-file screen of S1 reports no hit: S1's first float column (BMI) starts at draw 17,232.
- The replay kit's block table (below) lists the S2 blocks in the order the screen found them, which differs from file order only for the last two columns.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column 'Calories_kcal' | `random.seed(42)`, then 2540 × `50 + 850 * random.random()` | — | 0–2539 | 2540 of 2540 |
| F1B2 | , column 'Carbohydrates_g' | `random.seed(42)`, then 5080 × `0 + 100 * random.random()` | — | 2540–5079 | 2540 of 2540 |
| F1B3 | , column 'Proteins_g' | `random.seed(42)`, then 7620 × `0 + 50 * random.random()` | — | 5080–7619 | 2540 of 2540 |
| F1B4 | , column 'Fats_g' | `random.seed(42)`, then 10160 × `0 + 70 * random.random()` | — | 7620–10159 | 2540 of 2540 |
| F1B5 | , column 'Sugars_g' | `random.seed(42)`, then 15240 × `0 + 40 * random.random()` | — | 12700–15239 | 2540 of 2540 |
| F1B6 | , column 'Fiber_g' | `random.seed(42)`, then 12700 × `0 + 15 * random.random()` | — | 10160–12699 | 2540 of 2540 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s2_file.csv` | the S2 File food dataset as published (2,540 rows) |
| `s1_file.csv` | the S1 File patient dataset as published (1,000 rows) |
| `replay.py` | regenerates both datasets from `random.seed(42)`, compares every cell, writes `compare.csv` |
| `checks.py` | the consistency checks above (no generator) |
| `compare.csv` | file, id, column, published, generated, diff for all 22,240 values |
| `screen/s1_screen.json` | the detector's whole-file screen of S1 (no hit; see Technical notes) |
| `requirements.txt` | `numpy` (used by `checks.py`) |
| `sources/` | downloaded S1 File from the PMC Open Access bucket and a copy of S2; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding, first page of the article PDF; the article XML has no funding statement). "The author(s) received no specific funding for this work."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
