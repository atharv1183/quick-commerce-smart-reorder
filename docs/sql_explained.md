# The 14 SQL queries, explained for interviews

## The data in one paragraph
Instacart gives you **orders** (who ordered, their 1st/2nd/3rd… order, day of week, hour, and days since their
previous order) and **order lines** (which products were in each order, the order they were added to the cart, and a
`reordered` flag = 1 if this user had bought this product before). `op` in the SQL is all order lines (the "prior"
and "train" files stacked). Each user's last order is in a separate "train" (or "test") set. We use that as "the next
order" in the back-test.

**Three facts you must know before defending anything:**
1. **No calendar dates.** You only know day of week (0–6), hour and gap in days. So no DAU, no monthly trends.
2. **Every user has 4 to 100 orders.** Instacart removed light users, so "what % of users come back" is 100% by design.
3. **The gap is capped at 30.** "30" means "30 or more days". We read it as a lapse signal, not an exact number.

---

### 01 Dataset overview
**Question:** How big is the data? **How:** counts of users, orders, order lines and products.
**Why:** your credibility line, "I analysed N orders from M users". `orders_with_items` is lower than `orders` because
"test" orders have no products listed.

### 02 Order frequency
**Question:** How often do people order? **How:** per user, the max `order_number` = their total orders; then the
average and median of `days_since_prior_order`; the share of repeat orders placed within 7 days; the share at 30+.
**Why:** frequency is the north star of quick commerce. **Defend:** "Why median, not mean?" The gap is skewed and
capped at 30, so the median is the typical customer and the mean gets pulled around.

### 02b Orders by day of week and hour
**Question:** When are people active? **How:** count orders per (day, hour). **Why:** this is the stand-in for DAU,
and it tells you when to send a reorder reminder. **Defend:** "Isn't this DAU?" No. It's an activity pattern. Real DAU
needs dates and app opens, which the dataset doesn't have.

### 02c Gap distribution
**Question:** What does the time between orders look like? **How:** histogram of gap days 0–30. **Why:** spikes show weekly habits and lapses. That helps set the reminder timing in the PRD.

### 03 Repeat rate
**Question:** How much of a basket is stuff the user bought before? **How:** only orders after the 1st (on order 1
nothing can be a reorder). For each order, count items and reordered items. Then:
- `line_reorder_rate` = all reordered items ÷ all items
- `share_orders_majority_reorder` = orders where ≥50% of items are reorders

**Why:** this *is* the problem statement for Smart Reorder. **Defend:** "Why item-level, not user-level?" User-level
is 100% by construction (fact 2), so it says nothing.

### 04 Basket size
**Question:** How many items per order? **How:** count lines per order, then mean, median and 90th percentile.
**Why:** basket size is the AOV guardrail. Smart Reorder must not shrink baskets. Also, if the usual cart covers most of
a median basket, the feature saves real effort.

### 04b Basket distribution
Histogram of the same, capped at 30. Shows that most orders are small top-ups and a long tail is big shops.

### 05 Top reorder items
**Question:** Which products are bought again and again? **How:** per product, times ordered, times reordered and
reorder rate, keeping only products ordered ≥1,000 times (so a product bought twice and reordered once doesn't top the
list at 50%). **Why:** these are the anchor items of a "usual cart".

### 05b Department reorder rate
Same idea by department. The departments at the top of your result are the best Smart Reorder fit. The ones at the bottom should
stay in browsing. Quote the actual departments from `results/05b_department_reorder.csv`.

### 06 Drop-off: users reaching N orders
**Question:** How many users make it to their 5th, 10th, 20th… order? **How:** for each milestone, the share of users
whose total orders ≥ milestone. **Why:** a survival curve shows where customers fall away. **Defend:** "Isn't it 100% at
4?" Yes, by construction. The curve only means something from 5 onward.

### 06b Drop-off: lapse rate by order number
**Question:** At which order are people most likely to disappear for 30+ days? **How:** group orders by `order_number`
(20+ lumped together) and take the share with a gap ≥30. **Why:** if the lapse is higher on early orders, habit is
fragile early, so a "usual cart" matters most for new repeat customers. **Defend:** "Survivor bias?" Yes. Users at order
20 are, by definition, the loyal ones. Say this is a *correlation* that motivates the test, not proof.

### 07 Reorder rate by add-to-cart position
**Question:** Do people add their usual items first? **How:** for repeat orders, reorder rate at cart position 1, 2…25+.
**Why:** if early positions are mostly reorders, users rebuild the same list by hand before browsing. That's the exact
behaviour Smart Reorder automates. This is your most original finding.

### 08 Smart Reorder back-test
**Question:** Would a dead-simple "usual cart" rule actually be right? **How:**
1. For each user, take the share of their past ("prior") orders containing each product.
2. **Suggest** every product bought in ≥40% of past orders.
3. Compare with what they actually bought in their *next* order (the "train" order).
- **Precision** = suggested items they actually bought ÷ suggested items ("how much of the usual cart they'd keep")
- **Recall** = suggested items they bought ÷ all items in the next order ("how much of the basket we pre-filled")

**Why:** it turns "people repeat" into "a v1 with no ML would be right X% of the time". **Defend:** "Why 40%?" It's a
tunable threshold. A higher one gives better precision and lower recall. In production you'd pick it from the
removal-rate guardrail. "Is this leakage?" No. Suggestions use only prior orders; we score on a later order.

### 09 Usual basket sample
For 200 users with 10+ orders, their ≥40% items. This feeds the clickable prototype, so the demo shows real baskets, not
made-up ones.

---

## Questions you'll likely get
- **"What's the biggest limitation?"** US grocery from 2017, heavy users only, no dates and no app events. Good for
  behaviour patterns, not for sizing India or measuring abandonment. The survey covers abandonment.
- **"How would you do this at Pronto?"** Same queries on bookings: rebook rate, same-helper share, typical gap between
  bookings, lapse after booking 2, and a back-test of "suggest last helper + slot + tasks".
- **"Why DuckDB?"** It runs SQL directly on 33M+ CSV rows on a laptop, with no database server to set up.
