# Business recommendations

Based on the K-Means segmentation (4 segments from recency, visits and spend) and the analysis in `notebooks/04_cluster_insights.ipynb`. Numbers come from `reports/segment_profiles.csv`.

## What separates the segments
- Activity level and coupon use differ clearly: median visits go from 146 (segment 0) to 16 (segment 3), and the share of customers who redeemed coupons from 37.2% to 0.0%.
- Spend is concentrated: segment 0 is 35.5% of customers and 67.4% of spend. Segment 3 is 16.4% of customers and 2.2% of spend.
- Campaign reach is uneven: 2.6% of segment 0 never received a campaign, against 57.7% of segment 2 and 94.6% of segment 3.
- Department mix, time of day and demographics do not separate the segments (department gaps at most 2.5 points, demographic associations not significant). Targeting should be based on behavior.

## Segment 0: Loyal High-Value (35.5% of customers, 67.4% of spend)
Median 146 visits, 1.58 visits per week, basket value 30.0. Spend is stable (+7.3% in the last 13 complete weeks against the 13 before) and only 0.2% did not buy in the last 13 complete weeks.
- Protect the segment. Losing a small share of it costs more than any other segment.
- Set an early-warning trigger: a customer with recency above 8 days (the 95th percentile of the segment) is outside normal behavior.
- Prefer non-price benefits (loyalty status, early access, service). In this segment the targeted customers did not increase spend more than non-targeted ones (relative lift 0.98 to 1.00), and they already received 5.8 campaigns on average.

## Segment 1: Mid-Value, Cooling (27.5% of customers, 21.5% of spend)
Median recency 18 days, 65 visits, basket value 31.2. This is the only segment whose spend fell (-8.1% in the last 13 complete weeks), and 40 customers (5.8%) did not buy at all in that period.
- Retention is the priority. Trigger a reminder when the gap since the last purchase passes 31 days (the 75th percentile of the segment).
- Meat is a larger part of their spend (14.6% against 12.4% to 12.8% elsewhere) and meat and dinner products rank high in their basket. Offers on meat and dinner items are the first thing to test.
- 208 customers (30.2%) never received a campaign. Include them.

## Segment 2: Recent Low-Mid Value (20.6% of customers, 8.9% of spend)
Recent buyers (median recency 3 days) with 49 visits and a smaller basket than segments 0 and 1 (24.6 against 30.0 and 31.2, 10 items against 13 and 14). Spend is growing (+27.9% in the last 13 complete weeks, +36.8% between the two halves of the stable period, week 21 onward). Only 4.7% redeemed coupons and 297 customers (57.7%) never received a campaign.
- Grow basket value rather than visit count. Raising the median basket from 24.6 to the level of segment 1 (31.2) with the same visits would add about 323 per customer (28% of their median spend). This is an illustration, not a forecast.
- Bundles and cross-sell on prepared food, salads and chicken, which rank high in their baskets.
- Add them to campaigns. They are growing and mostly unreached so far.

## Segment 3: Lapsing Low-Value (16.4% of customers, 2.2% of spend)
Median recency 53 days, 16 visits, spend 320. 31.7% did not buy in the last 13 complete weeks. Spend of the segment as a whole is not falling (+11.9% in the last 13 complete weeks), so the issue is the customers who stopped, not a general decline. No customer redeemed a coupon and 94.6% were never targeted.
- Keep the cost low: one inexpensive win-back message to the 131 customers absent for more than 90 days (64 for more than 180 days). The segment is 2.2% of spend, so a large budget is not justified.
- Use it as a low-cost test group to learn which win-back message works, then apply the result to segment 1.

## Campaign design
- The data shows no measurable spend increase for targeted customers against non-targeted ones in the same segment (median relative lift 0.91 to 1.00 across all computed segment and type combinations). Targeting is not random, so this is a descriptive result, not proof that campaigns do not work.
- Next campaigns should include a random holdout group in each segment, so the effect can be measured.
- Segment 3 and, to a lower degree, segment 2 had too few targeted customers to measure anything.

## Limits
- The segments use three behavioral features. Silhouette is 0.32 and neighboring segments overlap: segments 1 and 2 have the lowest average silhouette (0.28 and 0.27) and 7% of segment 3 is closer to another segment.
- Product and department differences between segments are small. Product lifts are relative shares of the basket, not response to offers.
- Demographics exist for 801 of 2,500 customers, and none of them is in segment 3, so demographic comparisons cover segments 0 to 2 only.
- Spend rises gradually in the first 20 weeks for every segment and the last week is partial, so both are left out of the trend comparisons.
