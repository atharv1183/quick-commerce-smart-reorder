# Interview story (2 minutes): fill the blanks only from results/

**Situation.** Quick-commerce lives on repeat behaviour, so I wanted to know where repeat customers lose effort or drop off.

**What I did.**
1. Analysed __ orders from __ users (Instacart, SQL in DuckDB).
2. Surveyed __ people about abandoning carts and switching apps.
3. Timed the same 3 tasks in __ and __.

**What I found.**
1. __% of items in repeat orders are reorders.
2. People add their usual items first (__% reorders at cart positions 1–5 vs __% after).
3. A simple "items in 40%+ of your orders" rule pre-fills __% of the next basket at __% precision.
4. In the survey, the top abandonment reason was __ (__ of __ abandoners).
5. In the teardown, rebuilding a usual cart took __ taps.

**Decision.** Smart Reorder, a one-tap editable usual cart. It ranked __ of 3 on RICE against cart reminders and fee
transparency. I designed an A/B test on 7-day repeat rate that needs __ users per arm. Guardrails: removal rate, AOV and
new-item adds.

**Bridge to Pronto.** "Pronto isn't grocery, so I mapped it. The equivalent is *Rebook my usual*: same tasks, duration
and slot, with the same Pro as a preference. Your site already has Recurring bookings, so this targets people who repeat
but haven't committed, and moves them toward Recurring. The habit and lapse analysis carries over as a method. Stock-outs
and basket size don't. The real unknown is whether customers want the same Pro, and whether you can supply them without
slowing instant bookings. That's the first thing I'd test with your booking data."

**What I'd do differently.** A bigger and less student-heavy sample; real app events instead of 2017 US data; a
holdout-based back-test instead of a single next order.

---
### Likely follow-ups
- *"Why should we trust a US grocery dataset?"* For behaviour patterns, not market size. I said so in the PRD.
- *"Which number would you watch first after launch?"* Share of suggested items removed. It tells you fast if the
  prediction is wrong.
- *"What would make you kill the feature?"* AOV or new-item adds dropping past the agreed threshold while the
  primary metric is flat.
