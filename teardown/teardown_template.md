# App Teardown: <App A> vs <App B>

**Date tested:** YYYY-MM-DD  **Device / OS:** e.g. Android 14, Pixel 6a  **Location / pincode:** e.g. Bangalore 5600xx
**App versions:** A = x.y.z, B = x.y.z (Settings → About)

> Method: same device, same pincode, same day. Run the **same 3 tasks** in both apps, screen-record each
> (Android: Quick Settings → Screen record; iPhone: Control Centre), then count taps and seconds from the recording.
> Fill every cell from what you observed. If you didn't test something, write "not tested", don't guess.

## Tasks (identical in both apps)

| # | Task | Why it matters for Smart Reorder |
|---|------|----------------------------------|
| T1 | Fresh install → reach a browsable home with your address set | Onboarding friction |
| T2 | Build this cart from scratch: milk 500 ml, bread, eggs 6, a bag of chips, one detergent | Search + cart effort for a "usual" basket |
| T3 | (Needs an account with at least one past order. If you have none in an app, record what the reorder entry point shows and say so.) Next day: rebuild the *same* cart via whatever reorder path the app offers, then go to the pay screen (**stop before paying**) | Reorder flow, the core gap |

## How to measure (do this exactly the same way in both apps)

**Before recording**
- Android: Settings → Developer options → turn on **Show taps** (Settings → About phone → tap Build number 7 times to
  unlock Developer options). Every tap now shows as a white dot in the recording. iPhone has no tap dots, so say "tap"
  out loud with the mic on.
- Same phone, same Wi-Fi, same address, same day, ideally within the same hour. Log out / clear cart first.
- T1 needs a fresh install. To avoid using your main account, use a family member's number with their OK, or skip T1
  in the app where you already have an account and say so.

**Rules for counting** (write them in your teardown so anyone could repeat it)
- A **tap** = any touch that changes the screen or state: buttons, search box, keyboard "search", +/− on an item,
  dismissing a popup, picking a permission. **Typing letters doesn't count.** Record the search terms instead. Scrolls
  don't count as taps, but note long scrolls.
- **Start** the clock on the first tap of the task. **Stop** when the end state first appears (home loaded, cart has all
  5 items, pay screen visible).
- **Count from the recording, not live.** Play at 0.5× speed, note the timestamp of start and end, and count tap dots.
  Do it twice. If the two counts differ, count a third time and use the median.
- Repeat each task **twice per app** (T2 on two different days, for example) and report both runs or the average.
  Never report a single best run.
- Record anything that broke the flow: popups, upsells, out-of-stock, wrong first search result.

**Turn measurements into gaps**
A gap = *observation + number + why it hurts + link to other evidence.* For example (structure only, fill in your numbers):
> "Rebuilding a 5-item usual cart in App A took __ taps / __ s vs __ taps / __ s for a first-time build. The 'buy again'
> list is __ taps deep and adds items one by one. This matches the __% of survey respondents who say most of their order
> is repeat items (Q10)."

## Measurements

| Metric | App A | App B | Notes |
|---|---|---|---|
| T1 taps to home | | | |
| T1 seconds to home | | | |
| T1 permissions / OTP / popups shown | | | |
| T2 taps to full cart | | | |
| T2 seconds to full cart | | | |
| T2 searches that needed a retry (typo, wrong top result) | | | |
| T3 entry point to reorder (where? how many taps deep?) | | | |
| T3 taps to rebuild cart | | | |
| T3 seconds to rebuild cart | | | |
| Out-of-stock items in reorder: how handled? | | | |
| Fees shown: when first visible (home / cart / checkout)? | | | |
| Fee amounts on your T2 cart (delivery / handling / small cart / surge) | | | |
| Minimum order value shown? where? | | | |
| Taps from cart → pay screen | | | |
| Upsell / cross-sell interruptions between cart and pay | | | |

## Flow-by-flow notes (screenshots in `teardown/screens/`)

For each: **what works**, **friction observed** (with screenshot file name), **severity 1–3**.

### 1. Onboarding
### 2. Search & discovery
### 3. Cart
### 4. Checkout & fees
### 5. Reorder / "buy again"

## Heuristic score (1 = poor, 5 = great)

| Heuristic | A | B | Evidence (screenshot / measurement) |
|---|---|---|---|
| Visibility of total cost early | | | |
| Effort to repeat a past basket | | | |
| Recovery from out-of-stock | | | |
| Search tolerance (typos, Hindi/Kannada transliteration e.g. "doodh") | | | |
| Speed to pay | | | |

## 3 Gaps (each must cite a measurement or screenshot above)

| Gap | Evidence | User impact | Linked survey finding | Opportunity |
|---|---|---|---|---|
| 1. | | | | |
| 2. | | | | |
| 3. | | | | |

Tip: the strongest gaps connect three sources, e.g. *"Rebuilding the T2 cart took X taps in App A (teardown) +
Y% of next-basket items are predictable (Instacart back-test) + Z% of respondents say >half their items are repeats (survey)."*
