# Cluster insights and analysis

Notebook: `notebooks/04_cluster_insights.ipynb` (run from the `notebooks/` folder, top to bottom).

## Inputs
- `data/results/customer_segments_results.csv` (clusters, features, department shares, demographics).
- `data/processed/transactions_clean.csv`, `products_clean.csv`, `campaign_desc_clean.csv`, `campaign_table_clean.csv` for the trend, campaign and product analysis.

## Outputs

| File | Description |
|---|---|
| `reports/segment_profiles.csv` | One row per segment: size, share of spend, medians, coupon and campaign figures, trend |
| `reports/business_recommendations.md` | Findings and recommendations per segment, with the numbers they rely on |
| `reports/figures/insights_*.png` | Overview, weekly trend, coupons and campaigns, department mix, demographics |

## Sections of the notebook
1. Overview and profile table per segment.
2. Trend per segment (last 13 weeks against the 13 before, first against second half, share of customers with no purchase in the last 13 weeks).
3. Coupons and campaigns: redemption, campaign reach, and campaign response (targeted against non-targeted customers of the same segment).
4. Department mix (Kruskal-Wallis and size of the gap in points).
5. Products linked to each segment (lift with a bootstrap interval).
6. Demographics (chi-square and Cramér's V).
7. Time of day.
8. Summary and recommendations.

## Main findings
- Segment 0 (Loyal High-Value) is 35.5% of customers and 67.4% of spend. Segment 3 (Lapsing Low-Value) is 16.4% of customers and 2.2% of spend.
- Segment 1 is the only one whose spend fell in the last 13 complete weeks (-8.1%). Segment 2 is growing (+27.9%).
- Coupon use goes from 37.2% of customers in segment 0 to 0% in segment 3. Campaigns barely reach segments 2 and 3 (57.7% and 94.6% never targeted).
- Targeted customers did not raise their daily spend more than non-targeted ones of the same segment during campaigns (relative lift 0.91 to 1.00). Targeting is not random, so this is descriptive.
- Department mix, time of day and demographics do not separate the segments. Meat share is higher in segment 1 (14.6% against 12.4% to 12.8%).

## Method notes
- Trend windows use complete weeks only. The last week is partial and spend rises gradually in the first 20 weeks for every segment, so the first 20 weeks are left out of the half-against-half comparison.
- Campaign response compares average daily spend during a campaign with the same number of days before it. Combinations with fewer than 30 targeted or non-targeted customers are skipped (this removes segment 3 and most of segment 2).
- Product lift is the segment's share of spend in a commodity divided by the share in all customers. A commodity is reported only if the 5th percentile of 300 bootstrap resamples of customers stays above 1.
- Demographics exist for 801 customers, none in segment 3.
