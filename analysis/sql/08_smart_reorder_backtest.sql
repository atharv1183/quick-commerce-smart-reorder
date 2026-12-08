-- Smart Reorder back-test: how good is a naive "usual basket" rule?
-- Rule: predict every product the user bought in >= {{threshold}} of their past ('prior') orders.
-- Truth: the products in the user's next order (Instacart's 'train' order).
-- precision = share of suggested items the user actually bought next time
-- recall    = share of the next basket the suggestion covered
WITH n AS (
    SELECT user_id, COUNT(*) AS n_prior
    FROM orders
    WHERE eval_set = 'prior'
    GROUP BY user_id
),
freq AS (
    SELECT o.user_id, op.product_id, COUNT(*) * 1.0 / ANY_VALUE(n.n_prior) AS f
    FROM orders o
    JOIN op USING (order_id)
    JOIN n  USING (user_id)
    WHERE o.eval_set = 'prior'
    GROUP BY o.user_id, op.product_id
),
actual AS (
    SELECT o.user_id, op.product_id
    FROM orders o
    JOIN op USING (order_id)
    WHERE o.eval_set = 'train'
),
eval_users AS (SELECT DISTINCT user_id FROM actual),
pred AS (
    SELECT user_id, product_id
    FROM freq
    WHERE f >= {{threshold}}
      AND user_id IN (SELECT user_id FROM eval_users)
),
hits AS (
    SELECT COUNT(*) AS c FROM pred JOIN actual USING (user_id, product_id)
)
SELECT
    {{threshold}}                                                   AS threshold,
    (SELECT COUNT(*) FROM eval_users)                               AS users_evaluated,
    (SELECT COUNT(DISTINCT user_id) FROM pred) * 1.0
        / (SELECT COUNT(*) FROM eval_users)                         AS share_users_with_suggestion,
    (SELECT COUNT(*) FROM pred)                                     AS suggested_items,
    (SELECT COUNT(*) FROM actual)                                   AS next_basket_items,
    (SELECT c FROM hits)                                            AS hits,
    (SELECT c FROM hits) * 1.0 / NULLIF((SELECT COUNT(*) FROM pred), 0)   AS precision,
    (SELECT c FROM hits) * 1.0 / NULLIF((SELECT COUNT(*) FROM actual), 0) AS recall;
