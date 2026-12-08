# Survey playbook: 40+ responses in about 5 days

## 1. Build the form (30 min)
- `survey/google_form_questions.md` has every question. Copy titles **exactly**, including the "Q1." prefix.
- Settings → Responses: **Collect email addresses = Do not collect**. Turn off "Limit to 1 response" (it forces a sign-in, which
  costs responses).
- Preview it on your phone. It should take under 2 minutes.
- Test it: submit 1 response yourself, download the CSV, run `python survey/analyze_survey.py <file>`. If a column
  isn't found, a title doesn't match. Fix it, then **delete your test response** (Responses → ⋮ → Delete all).

## 2. Share it (target 40, so you stay above 30 even after dropping bad rows)
| Channel | How | Expect |
|---|---|---|
| Hostel / batch WhatsApp groups | Message A below, then one reminder 2 days later | Most responses |
| Family groups | Message B; ask 2–3 relatives to forward it | Adds non-student users (reduces bias) |
| Direct messages to 15 friends who use Blinkit/Zepto | Personal message; ask them to forward to 2 people | Highest completion |
| Club / department channels, LinkedIn post | Message A | Long tail |

**Message A (students):**
> Hey! I'm doing a product project on quick-commerce apps (Blinkit, Zepto, Instamart). 2-minute anonymous form,
> no email needed 🙏 [link]. Would really help if you forward it to 2 people who order from these apps!

**Message B (family):**
> Namaste 🙏 I'm doing a college project on grocery delivery apps like Blinkit and Zepto. Short anonymous form,
> takes 2 minutes: [link]. Please fill it and forward it to anyone who orders groceries online. Thank you!

Track the count daily. If you're under 20 by day 3, DM people one-to-one. That works much better than group messages.

## 3. Follow-up calls (3–5 people, 10 min each)
Pick respondents who abandoned a cart (Q5 = Yes) and are happy to talk. Ask: *"Walk me through the last time you left a
cart. What were you trying to buy? What happened right before you left? What did you do instead?"* Write down
**exact quotes**. One real quote beats a percentage in a PRD.

## 4. Clean and analyse
1. Download the CSV → `survey/responses.csv` (it's gitignored; raw responses stay off GitHub).
2. Drop junk rows (blank answers, obvious jokes). **Write down how many you dropped and why.** That's part of your method.
3. `python survey/analyze_survey.py survey/responses.csv`

## 5. Hand-check the open-text tags (`results/survey_open_text.csv`)
The auto tags are keyword matches and **will be wrong sometimes**. For example, "time" can tag a fee complaint as
`slow_delivery`. For every row:
1. Read the answer and decide its real theme(s) from: `fees`, `out_of_stock`, `price_compare`, `slow_delivery`,
   `effort_rebuild_cart`, `payment`, `min_order`, `app_ux`, `other`.
2. Write it in `your_theme_after_review`.
3. Count your themes (Excel pivot, or `pandas value_counts`). **Use your counts, not the auto counts.**
4. Note how many auto tags you changed. "I re-coded X of Y answers" shows rigour in an interview.

## 6. Write `survey/findings.md` using this format
```
n = __ responses (__ dropped as junk). Collected <dates> via WhatsApp groups + direct messages.

Pain points (abandoners = people answering Yes to Q5, n = __):
1. <reason>: __ of __ abandoners (__%). Quote: "…"
2. …
(4–6 total; each needs a count from results/survey_summary.json or your hand-coded theme counts)

Switching: __% switched or use several apps; top reason <reason> (__%).
Smart Reorder signal: __% said more than half their order is repeat items; __% rated reorder interest 4–5 of 5.

Sample bias: convenience sample of students and family, mostly <city>, mostly 18–24, small n. Self-reported
behaviour, not logged data. Results show direction, not market share.
```
Copy every number from `results/survey_summary.json` or your own theme counts. Don't round to a nicer number.
