EDA and feature engineering
===========================

Notebook: notebooks/02_eda_feature_engineering.ipynb. Run it from the notebooks folder, top to bottom. It reads the two SQL exports in data/exports and the cleaned tables in data/processed, and writes four files to data/features.


What the data looks like
------------------------

The customers are active. The median customer made 73 visits, spent about 2,038 and last shopped 6 days before the end of the data. 81% bought in the last 30 days and only 2.8% have been away for more than 180 days. Spend is moderately concentrated: the top 10% of customers account for about 33% of spend and the top 20% for about 52%.

Coupons are used by a minority. 434 customers (17%) redeemed at least one coupon, and they spend about 2.5 times more than the rest (5,914 against 2,328). That is a correlation, not an effect, because the most active customers are also the most likely to use coupons. 63% of customers (1,584) received at least one campaign.

By department, grocery is about 55% of the average customer's spend, then drug and general merchandise (14%), meat (13%) and produce (7%). Department shares barely move with activity (the strongest correlation with any behavioral feature is 0.09), so department mix is its own dimension and is not a good basis for segmenting.

Visits rise in the afternoon (17:00 is the busiest hour at 10%, and about 57% of baskets fall between 10:00 and 18:00). Spend per week shows a clear weekly rhythm, but since day is a relative index we did not attach weekday names to it.

For campaigns we compared each household's average daily spend during a campaign with the same number of days before it, for targeted and non-targeted households, and divided the two changes to get a relative lift. For all 30 campaigns the median lift is 0.97 to 0.99 by campaign type, so targeted households did not increase spend more than the others. Targeting was not random, so this describes the data and does not prove anything about campaign effectiveness.


Features
--------

We have 17 behavioral features per customer. 13 come from customer_view and 4 are calculated in the notebook from the transactions.

Dropped or changed from the view: last_purchase_day is removed because it carries exactly the same information as recency. The coupon and match discounts are stored as negative numbers, and log cannot handle negatives, so we take the absolute value (there were no positive values, so this does not change the meaning).

The four derived features:

- baskets_per_week: visits divided by the weeks between the first and last purchase.
- active_span_days: days from first to last purchase, plus 1. It is not the customer's real age, because the data starts on day 1 for everybody. A customer who stopped buying gets a short span, so it moves together with recency (correlation -0.58 after log, -0.84 on raw values).
- dept_entropy: entropy of the spend split across departments. 0 means one department only, higher means more varied shopping.
- disc_ratio: total discounts (retail, coupon, coupon match) divided by sales plus discounts, so the discount as a share of the price before discounts.

Demographics are not features. 1,699 of 2,500 customers have none.


Skewness, log and scaling
-------------------------

Most features are heavily skewed to the right, with a few very large customers. K-Means uses distances, so those customers would dominate. We apply log1p to every feature with skewness above 1 and then StandardScaler to all of them. The log helped most features a lot, but five still have skewness above 1 in absolute value afterwards: zero_sales_transactions, coupon_match_discount_amount, coupons_redeemed, baskets_per_week and active_span_days (active_span_days is skewed to the left, so the log is not applied to it).

We did not remove outliers. The IQR rule flags many customers, but they are real customers and the log reduces their pull. For the mostly-zero columns (coupons, zero-sales baskets) IQR is zero, so any positive value counts as an outlier, which is just normal behavior.


Why only recency, visits and spend
----------------------------------

The correlations show groups of features that measure the same thing:

- Size of activity: total_spend, total_items, unique_products, total_transactions, active_days, baskets_per_week. After the log they are even more correlated (spend against visits goes from 0.65 to 0.84).
- Basket size: avg_basket_value and avg_items_per_transaction (0.93).
- Coupons: coupon_discount_amount and coupon_match_discount_amount (0.83).
- Time: recency and active_span_days.

Putting all of them into K-Means would count the same information several times. Some features are also weak on their own: zero_sales_transactions is 0 for 99.7% of customers, coupons_redeemed is 0 for 83%, and the coupon discount is 0 for 30%. The log does not fix a column that is mostly zeros.

So we picked one feature per idea and compared six candidate sets after log and scaling, using the Hopkins statistic (above about 0.75 means the data tends to form clusters) and the silhouette for K = 2 to 6:

- rfm: recency, total_transactions, total_spend
- rfm_basket: recency, total_transactions, avg_basket_value
- rfm_plus_basket: rfm plus avg_basket_value
- rfm_plus_discount: rfm plus disc_ratio
- previous_proposal: recency, total_transactions, avg_basket_value, coupon_discount_amount
- behavior_mix: recency, total_spend, avg_basket_value, baskets_per_week, dept_entropy, disc_ratio

rfm has the highest silhouette at every K, an average of 0.313 for K = 3 to 5 against 0.222 for previous_proposal, and a Hopkins statistic of 0.894. Adding basket value or discount ratio lowers the silhouette. total_transactions and total_spend are correlated at 0.84 after log, which is normal in classic RFM and acceptable here because this set gives clearer and more stable clusters. The remaining features are used to describe the clusters after they are made. active_span_days cannot be used together with recency.


RFM segments
------------

Separately from K-Means, every customer gets an R, F and M score from 1 (weakest) to 4 (strongest) using quartiles, and a rule-based RFM segment: Low Activity (35%), Champions (30%), Loyal (15%), Recent Light Buyers (15%) and At Risk (5%). The scores are relative, so a low R score does not mean the customer is gone, only that they are further out than the others (81% bought in the last 30 days). We use these segments later as a sanity check on the K-Means result.


Output files
------------

- features_clustering.csv: the 17 features, original values, no missing values.
- features_clustering_scaled.csv: the same after log and scaling.
- feature_recommendations.csv: skewness, whether log is needed, most correlated feature and a note for each feature.
- rfm_segments.csv: R, F, M scores and RFM segment per customer.
