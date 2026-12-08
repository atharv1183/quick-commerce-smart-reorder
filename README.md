# Quick-Commerce Repeat-Order & Cart Abandonment Analysis + Smart Reorder PRD

APM portfolio project. Every number in the PRD, dashboard and CV bullets is computed by a script from
the real dataset and your real survey. Nothing is typed in by hand. Synthetic test data is
marked and the PRD/CV scripts refuse to use it.

```
analysis/   SQL (DuckDB) + runner         -> results/metrics.json, results/*.csv
survey/     question bank + analyser      -> results/survey_summary.json
teardown/   2-app teardown template       (you fill it in by hand)
prd/        PRD template, RICE inputs     -> prd/PRD_smart_reorder.md
dashboard/  Streamlit dashboard + clickable Smart Reorder prototype
cv/         bullet generator              -> cv/cv_bullets.md (with a source for every number)
tests/      synthetic fixtures + dashboard smoke test
tools/      make_report.py -> docs/project_report.pdf (status report, regenerate after each step)
```

**Current status:** tooling built and tested on synthetic data; real-data run, survey and teardown in progress.
See [docs/project_report.pdf](docs/project_report.pdf).

Setup: `pip install -r requirements.txt` (Python 3.10+).

---

## Step 0: Smoke-test the pipeline (2 min, fake data)
```
python tests/make_fixtures.py
python analysis/run_analysis.py --data-dir data/fixture
python survey/analyze_survey.py survey/fixture/responses.csv
python prd/build_prd.py --allow-missing
streamlit run dashboard/app.py
```
Everything will be stamped FIXTURE. `cv/make_bullets.py` will refuse to run. That is expected.
Delete `results/` afterwards.

## Step 1: Data analysis (day 1–2)
1. Download **Instacart Market Basket Analysis** from Kaggle (needs a free account; accept the competition rules):
   kaggle.com/competitions/instacart-market-basket-analysis/data. Unzip the 6 CSVs into `data/instacart/`
   (`orders.csv`, `order_products__prior.csv`, `order_products__train.csv`, `products.csv`, `aisles.csv`, `departments.csv`).
2. `python analysis/run_analysis.py --data-dir data/instacart` (a few minutes; ~8 GB RAM recommended).
3. Read each file in `analysis/sql/`. You must be able to explain every query in an interview.

What each metric is, and the honest caveats:

| You asked for | What the SQL computes | Caveat to state |
|---|---|---|
| DAU / order frequency | Orders per user, days between orders, orders by day-of-week × hour (`02*`) | No calendar dates in Instacart, so **true DAU is impossible**. Say "activity proxy". |
| Repeat rate | Item-level reorder rate and share of repeat orders that are mostly reorders (`03`) | Every Instacart user has 4+ orders, so "% users who return" is 100% by construction. Don't quote it. |
| Basket size | Mean / median / p90 items per order (`04*`) | |
| Top reorder items | Top 20 products by reorders, plus department reorder rates (`05*`) | |
| Drop-off points | Share of users reaching N orders; 30+ day lapse rate by order number (`06*`) | No app events, so **cart abandonment can't be measured in this dataset**. The survey covers it. |
| *(bonus)* evidence for the feature | Reorder rate by add-to-cart position (`07`); back-test of a "usual basket" rule against each user's next order (`08`) | Precision/recall of a naive rule. A v1 baseline, not a model. |

## Step 2: User research (day 2–6)
1. `python survey/questions.py > survey/google_form_questions.md` and build the Google Form from it. **Copy question
   titles exactly** (the analyser matches columns by "Q1.", "Q2." etc.). Turn off email collection.
2. Share it with classmates, hostel/PG groups and family WhatsApp groups. Aim for **40+** to land safely above 30.
   Also do **3–5 short follow-up calls** (10 min) with people who abandoned carts. Quotes from these make the PRD.
3. Responses tab → ⋮ → Download responses (.csv) → save as `survey/responses.csv`.
4. `python survey/analyze_survey.py survey/responses.csv`, then **hand-code** `results/survey_open_text.csv`
   (the auto tags are only a first pass).
5. Write 4–6 pain points with counts in `survey/findings.md`. Include the sample bias (students and family, mostly
   one city, small n).

## Step 3: Teardown (day 6–8)
Copy `teardown/teardown_template.md` to `teardown/teardown.md`. Pick 2 apps you can actually order from at your
pincode (e.g. Blinkit + Zepto or Instamart). Run the same 3 tasks in each, screen-record, count taps and seconds from
the recording, save screenshots to `teardown/screens/`. **Stop at the payment screen.** You don't need to place
orders. Each of your 3 gaps must cite a measurement.

## Step 4: PRD (day 8–10)
1. Edit `prd/rice_inputs.json`: revise impact/confidence/effort with your reasoning, set `reviewed_by_me: true`.
   Reach is pulled from your data automatically.
2. Optional: set `adoption_assumption` and `frequency_lift_assumption` to get a projected impact. These are
   **your stated assumptions**, so the PRD and CV label the result "projected".
3. `python prd/build_prd.py`. It fails if any number is missing. Then fill the ✍️ sections (teardown gaps, prototype
   link, thresholds) and trim to 2 pages. Export to PDF from Google Docs or VS Code.

## Step 5: Dashboard + prototype (day 10–11)
`streamlit run dashboard/app.py`. Tabs: overview KPIs, frequency & drop-off, baskets, survey, a **clickable Smart Reorder
prototype** (real "usual baskets" from 200 dataset users), and the PRD numbers. Deploy free on Streamlit Community Cloud. Note
that the raw Instacart CSVs are too big for GitHub; commit `results/` only. `python tests/test_dashboard.py` smoke-tests it.

## Step 6: CV bullets (day 11)
`python cv/make_bullets.py` writes `cv/cv_bullets.md`: 3 bullets plus a table tracing every number to a file and key.
It drops any claim whose evidence is weak or missing (survey under 30 responses, unreviewed RICE, no projection
assumptions, a lapse difference under 1.2×) and tells you why. Edit the wording freely, but **never change a number**.

## Status report
`python tools/make_report.py --repo-url <this repo's URL>` rebuilds `docs/project_report.pdf`. It marks a step Done only when
its output files exist, adds real headline numbers once `results/` holds non-synthetic outputs, and never shows fixture values.
Commit `results/` and the new PDF after each step.

## Before applying
- Check what Pronto actually sells and tailor the PRD framing to it. "Smart Reorder" maps to "rebook my usual" for a
  services app just as well as to groceries.
- Publish: GitHub repo (README with 3 key charts + PRD PDF link) + live Streamlit link.
