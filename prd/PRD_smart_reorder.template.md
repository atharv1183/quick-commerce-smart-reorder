# PRD: Smart Reorder, a one-tap "usual cart"

**Author:** ✍️ your name · **Status:** Draft (portfolio project) · **Data:** {{metrics:_meta.source}}, {{metrics:dataset.orders|int}} orders from {{metrics:dataset.users|int}} users; survey of {{survey:n_responses|int}} people; teardown of 2 apps.

## 1. TL;DR
Most quick-commerce orders are repeats, yet users rebuild them by hand. Smart Reorder puts a pre-filled, editable "your usual" cart on the home screen so a repeat order takes one tap plus edits. A simple rule (items bought in ≥{{metrics:backtest.threshold|pct}} of past orders) already predicts next-basket items with **{{metrics:backtest.precision|pct}} precision** and covers **{{metrics:backtest.recall|pct}} of the next basket** in a back-test on {{metrics:backtest.users_evaluated|int}} users.

## 2. Problem & evidence
**Repeat orders dominate.** {{metrics:repeat.line_reorder_rate|pct}} of items in repeat orders were bought by that user before; in {{metrics:repeat.share_orders_majority_reorder|pct}} of repeat orders, most of the basket is reorders. Median basket: {{metrics:basket.median_items_per_order|int}} items.

**Users rebuild the usual first.** Items at cart positions 1–5 are reorders {{metrics:cart_position.reorder_rate_positions_1_5|pct}} of the time vs {{metrics:cart_position.reorder_rate_positions_6_plus|pct}} from position 6 on. People retype their staples before they browse.

**Habit is fragile early.** The 30+ day lapse rate is {{metrics:dropoff.lapse_rate_order_2|pct}} for the 2nd order vs {{metrics:dropoff.lapse_rate_order_20_plus|pct}} for the 20th+. Median gap between orders: {{metrics:frequency.median_days_between_orders|int}} days.

**What users say** ({{survey:n_responses|int}} responses; {{survey:abandon.abandon_rate|pct}} left a cart in the last 30 days):
{{prd:survey_reasons_md}}

{{survey:repeat_behaviour.share_more_than_half_repeat_items|pct}} say more than half of a typical order is items they've bought before; {{survey:repeat_behaviour.share_cart_build_over_5_min|pct}} spend over 5 minutes building a cart. Why they switch apps:
{{prd:switch_reasons_md}}

**What competitors do (teardown):** ✍️ paste your 3 gaps with the tap and second counts from `teardown/`.

*Caveat: Instacart is US grocery data (2017), and its users all have 4+ orders. I use it for behaviour patterns, not Indian market sizing. The survey is a convenience sample of students and family.*

## 3. Goals & non-goals
**Goals:** cut the effort of a repeat order; raise order frequency among users with 3+ orders.
**Non-goals (v1):** ML recommendations, subscriptions/auto-delivery, new-user personalisation.

## 4. Users & stories
1. As a **hostel student restocking snacks and milk weekly**, I want my usual items in one tap so I can order in under a minute.
2. As a **parent doing a mid-week top-up**, I want to edit the usual cart (remove, change quantity) before paying so I don't over-buy.
3. As a **user whose usual item is out of stock**, I want a clearly marked substitute or a "skip" so the cart doesn't silently change.
4. As a **price-conscious user**, I want the total *including fees* on the usual-cart card so I'm not surprised at checkout.
5. As a **user trying new things**, I want the usual cart to stay out of my way when I'm browsing.

## 5. Solution (v1)
- **Home card** "Your usual · N items · ₹total incl. fees · ETA" for users with ≥3 past orders. Tap opens the pre-filled cart.
- **Rule:** items bought in ≥{{metrics:backtest.threshold|pct}} of past orders, last-ordered quantity, sorted by frequency. Stock checked live; out-of-stock items greyed out with 1 substitute.
- **Edit-first cart:** swipe to remove, ± quantity, "add more" goes back to browsing with the cart kept.
- **Entry points:** home card, post-delivery "Save as usual", reorder push at the user's typical gap (median {{metrics:frequency.median_days_between_orders|int}} days in the dataset; per-user in production).
- ✍️ Add a link or screenshot of your prototype (dashboard tab "Prototype").

## 6. Success metrics
| Type | Metric | Why |
|---|---|---|
| **North star** | Orders per active customer per week | The habit we want to build |
| Primary (test) | % of eligible users placing another order within 7 days | Baseline proxy from data: {{prd:ab.baseline|pct}} of repeat orders come within 7 days |
| Adoption | % of eligible sessions that tap the usual card; % of orders via Smart Reorder | Is it used? |
| Effort | Median time from app open to payment, repeat orders | The problem we're solving |
| Guardrail | Share of suggested items the user removes (back-test precision was {{metrics:backtest.precision|pct}}, so expect roughly the rest to be removed) | Prediction quality |
| Guardrail | Average order value and items per order | Don't shrink baskets |
| Guardrail | New-product add rate | Don't kill discovery |
| Guardrail | Cancellations and refunds; home screen load time | Ops and performance |

## 7. A/B test plan
- **Unit:** user, randomised 50/50; eligible = ≥3 past orders. **Control:** current home. **Treatment:** usual card + push.
- **Primary:** 7-day repeat-order rate. Baseline {{prd:ab.baseline|pct1}}; to detect a {{prd:ab.mde_relative|pct}} relative lift (α = {{prd:ab.alpha|raw}}, power = {{prd:ab.power|pct}}) we need **{{prd:ab.n_per_arm|int}} users per arm** ({{prd:ab.n_total|int}} total).
- **Duration:** at least 2 full weeks (weekly ordering cycle), longer if eligible traffic is below the sample size.
- **Checks:** sample-ratio mismatch, novelty effect (compare week 1 vs week 2), segment by city and order count.
- **Decision rule:** ship if primary metric is significantly up and no guardrail drops by more than its pre-agreed threshold; ✍️ set thresholds.

## 8. Prioritisation (RICE)
Reach = % of active users per quarter, computed from the data; impact, confidence and effort are my estimates.

{{prd:rice_table_md}}

**Decision:** {{prd:rice_winner}} ranks first.

## 9. Projected impact
{{prd:projection_md}}

## 10. Applying this to Pronto: "Rebook my usual"
Pronto sells house help in minutes, not groceries. Its website (read Dec 2026; check in the app) lists Instant, Scheduled and
Recurring bookings, says recurring visits "auto-assign" the best available Pro, and doesn't say you can pick or rebook the same Pro.
The equivalent of Smart Reorder is **a one-tap "Rebook my usual" card: same tasks, same duration, usual slot, and "same Pro if
available" as a preference**, for customers who book repeatedly but haven't committed to a recurring plan. It also works as a
stepping stone into Recurring.

| Grocery insight | Carries over? | Why / what to measure at Pronto |
|---|---|---|
| Most repeat baskets are mostly reorders | Likely, needs Pronto data | Task bundles (e.g. sweeping + utensils) probably repeat. Measure the share of bookings matching the user's previous task set. |
| Users rebuild the usual first (cart position) | Partly | Booking has fewer steps than a 10-item cart, so the effort saved per booking is smaller. Trust in the person matters more than effort. |
| Usual-basket back-test | Method carries, numbers don't | Re-run as "predict next booking = last task set + duration". Precision means "booked the same thing". |
| Early lapse risk | Method carries | Lapse after the 2nd booking. Same query on booking history. |
| Basket size / AOV guardrail | Becomes hours per booking | Rebooking must not shrink duration. |
| Survey abandonment reasons (fees, stock) | Mostly no | Stock-outs don't exist. The equivalents are helper availability, ETA and trust. Needs a new survey. |
| Same item = same quality | **Doesn't carry** | The same Pro is not guaranteed. The unknown is whether customers want the same person, and whether Pronto can supply them. That's the biggest open question. |

**Changed metrics:** north star = bookings per active household per week. Guardrails = Pro acceptance rate and
time-to-assign (a "same Pro" preference must not slow instant bookings), cancellations, and ratings.

## 11. Risks & open questions
- Bad suggestions erode trust → start with a conservative threshold and track removals.
- Smaller baskets if users stop browsing → AOV guardrail; "you might also need" row below the usual cart.
- Cold start for new users → feature hidden until 3 orders.
- ✍️ Open question from your teardown or survey.
