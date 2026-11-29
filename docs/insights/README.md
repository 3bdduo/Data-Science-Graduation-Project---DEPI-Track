Cluster insights
================

Notebook: notebooks/04_cluster_insights.ipynb. Run it from the notebooks folder, top to bottom. It reads data/results/customer_segments_results.csv and the cleaned transactions, products and campaign tables.

The clustering used only recency, visits and spend. So any difference between segments in coupons, departments, demographics or trend is something we test, not something we built in. That is the point of this step.


Segment trend
-------------

The segment names come from one snapshot, so we check them against the spend trend: spend in the last 13 complete weeks against the 13 weeks before, the first half against the second half, and the share of customers who did not buy at all in the last 13 weeks. The last week is left out because the data ends mid-week, and the first 20 weeks are left out of the half-against-half comparison because spend climbs gradually in that period for every segment.

- Segment 0 is stable and high: +7.3% over the last 13 weeks, only 0.2% did not buy.
- Segment 1 is the only one that fell: -8.1%, and 5.8% did not buy at all. The name "Cooling" holds.
- Segment 2 is growing: +27.9% in the last 13 weeks and +36.8% between the two halves. "Low-Mid" describes where it is now, not where it is going.
- Segment 3: 31.7% did not buy in the last 13 weeks, which supports "Lapsing". The segment as a whole is not falling (+11.9%), so the problem is the customers who stopped, not a general decline.

These are indicators, not verdicts. A customer who started late looks like growth, and short windows are sensitive to seasonality.


Coupons and campaigns
---------------------

Coupon use drops with segment value: 37.2% of customers redeemed a coupon in segment 0, 11.6% in segment 1, 4.7% in segment 2 and 0% in segment 3. Campaign reach drops the same way. Customers received on average 5.84, 2.32, 0.79 and 0.06 campaigns, and 94.6% of segment 3 and 57.7% of segment 2 never received one.

To see how segments respond, we compare for each campaign the average daily spend during the campaign with the same number of days before it, for targeted and non-targeted customers of the same segment, and take the median over campaigns. Combinations with fewer than 30 customers in either group are skipped, which removes segment 3 and most of segment 2. The relative lift is between 0.91 and 1.00 everywhere it could be computed, so targeted customers did not increase their daily spend more than the others. Targeting is not random, so this is descriptive.


What does not separate the segments
-----------------------------------

Department mix. The largest gap between segments in any department is 2.5 percentage points. With 2,500 customers even small gaps can be statistically significant (Kruskal-Wallis flags meat, drug and general merchandise, and deli), so we look at the size of the gap too. The clearest one is meat: 14.6% in segment 1 against 12.4% to 12.8% elsewhere.

Time of day. Nearly identical across segments, with a largest gap of 1.6 points. There is no point in timing messages by segment.

Demographics. Tested with chi-square and Cramér's V. The smallest p-value is 0.08 and the highest Cramér's V is 0.10, which is a very weak association. Only 801 customers have demographics (561, 174 and 66 in segments 0 to 2, none in segment 3), so the test covers three segments. Age, income and household size do not predict the segment here, which means targeting should be built on behavior.


Products
--------

For each commodity we calculate lift: the segment's share of spend on it divided by the share across all customers. To avoid noise we bootstrap customers 300 times and only report a commodity if the 5th percentile of the lift stays above 1, and only for commodities with at least 0.3% of total spend. The differences are small, with reliable lifts of 1.05 to 1.27 for the large segments.

- Segment 0: paper towels, laundry detergent, trash bags.
- Segment 1: smoked meats, cakes, dry dinner mixes, so meat and dinner.
- Segment 2: cakes, salad bar, salads and dips, so prepared food.
- Segment 3: cakes and chicken have high lifts, but the segment is 2.2% of spend, so a few customers can move those numbers.

This is a share of the basket, not a sign that these customers would respond to offers on those products.


Concentration
-------------

Segments 0 and 1 together are 63% of customers and 89% of spend. Inside segment 0, the top 10% of customers hold 23% of its spend, so the segment is not dependent on a handful of people.


Outputs
-------

- reports/segment_profiles.csv: one row per segment with size, share of spend, medians, coupon and campaign figures and trend.
- reports/business_recommendations.md: findings and recommendations per segment.
- the insights figures in reports/figures: overview, weekly trend, coupons and campaigns, department mix, demographics.
