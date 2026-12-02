Customer Segmentation and Campaign Analytics
============================================

Live demo

Dashboard: https://customer-segmentation-depi.streamlit.app

API docs: https://data-science-graduation-project-dep.vercel.app/docs


What this project is
--------------------

We split the customers of a supermarket chain into segments based on how they shop, then turn those segments into advice marketing can act on. The data is the Dunnhumby "The Complete Journey" dataset: 2,500 households followed for 711 days (about 2.6 million transaction rows), plus demographics, campaigns and coupons. There are no labels, so the model is unsupervised: K-Means on customer-level features that we build with SQL and pandas.

The final model uses only three features (recency, number of visits, total spend) and gives four segments. Everything else we know about a customer (coupons, departments, demographics, campaigns) is used afterwards to describe the segments, not to create them.


How we got there
----------------

Cleaning. We removed rows that are not customer purchases: quantity of zero, and non-merchandise lines (fuel, coupon lines, store supplies, miscellaneous transactions). Those were 8.5% of total sales, mostly fuel, and they inflated spend and visit counts. They are matched by exact department and commodity names, because a keyword match would also hit real food like "CRACKERS/MISC BKD FD". Excluded rows are saved with the reason. Rows that look odd but are real purchases (free items, very large quantities) are kept and flagged.

Database. The cleaned tables go into MySQL with primary and foreign keys. One view gives a row per customer (spend, items, visits, products, recency, coupons, campaigns, demographics) and a second view gives the share of spend per department group.

Features. We ended up with 17 behavioral features per customer: 13 from the SQL view and 4 we derived (visits per week, active span, department entropy, discount ratio). A lot of them say the same thing. Spend, items and distinct products correlate at 0.97 or more, visits and active days at 0.99, so using them all would count the same information several times. We kept one feature per idea: recency (when), total_transactions (how often) and total_spend (how much). Six candidate feature sets were compared and this one had the best silhouette at every K, with a Hopkins statistic of 0.89, which means the data does have cluster structure. Adding basket value or discount ratio made the silhouette worse, so they stayed as descriptive features.

Demographics are not used for clustering. They exist for 801 of 2,500 households only, and none of the 801 falls in the smallest segment.

Clustering. The three features are skewed, so we apply log1p and then StandardScaler. Without the log the silhouette looks higher (0.43 at K = 4), but only because a handful of extreme customers form tiny clusters of 24 to 73 customers. With the log the clusters are balanced. K was chosen with a rule we wrote before looking at the final numbers: K between 3 and 6, smallest cluster at least 5% of customers, silhouette within 0.02 of the best, and stability (ARI over 80% subsamples) of at least 0.9, then the largest K that passes. That gives K = 4.


Result
------

Four segments, numbered by median spend:

- Loyal High-Value: 887 customers (35.5%), 67.4% of spend. Median of 146 visits (about 1.6 a week), last purchase a couple of days ago, and spend is stable.
- Mid-Value, Cooling: 688 customers (27.5%), 21.5% of spend. Median recency 18 days, and the only segment whose spend is falling (-8.1% over the last 13 complete weeks).
- Recent Low-Mid Value: 515 customers (20.6%), 8.9% of spend. Recent buyers with smaller baskets. Spend is growing (+27.9%) and most were never reached by a campaign.
- Lapsing Low-Value: 410 customers (16.4%), 2.2% of spend. Median recency 53 days and about a third did not buy in the last 13 weeks.

Silhouette is 0.32 and the elbow curve has no clear elbow, so these segments cut a continuous range of activity rather than separate islands. Neighboring segments overlap. The segments differ in activity, coupon use and campaign reach. They do not differ in department mix, time of day or demographics, so targeting should be based on behavior. Targeted customers did not raise their spend more than non-targeted customers of the same segment during campaigns, but targeting was not random, so that is a description and not proof that campaigns fail. The full analysis is in docs/insights/README.md and the recommendations are in reports/business_recommendations.md.


What is built on top of the model
---------------------------------

A Streamlit dashboard for stakeholders (overview, exploration, customer search, a tab to try the model, recommendations). A FastAPI service that returns the segment for a given recency, visits and spend. A small Next.js website with the same model built in. The API and the website run on numpy-style arithmetic from a JSON file, so they do not need scikit-learn at runtime.


Running it
----------

Install with pip install -r requirements-dev.txt and run the notebooks from the notebooks folder.

1. Put the raw Dunnhumby CSV files in data/raw and run python scripts/clean_data.py.
2. Build the database (sql/00 to 04, db/load_data.py, db/export_views.py). The exported files are already in the repository, so you can skip this step.
3. Run notebooks 02, 03 and 04 in order.
4. Run python api/export_model.py to write the model JSON used by the API, the dashboard and the website.
5. streamlit run streamlit_app/app.py for the dashboard and uvicorn api.main:app for the API.


Things to know about the data
-----------------------------

- day is a relative index from 1 to 711, not a calendar date.
- Demographics cover 801 of 2,500 households. They describe segments, they do not build them. The 801 are a biased subset: none of them falls in segment 3 (Lapsing Low-Value), so demographic comparisons cover segments 0 to 2 only and households that answer demographic surveys are the more engaged ones.
- transactions_clean.csv is 163 MB and is not committed. Recreate it with scripts/clean_data.py.
- The model only knows activity level. Inputs for new customers must be measured over a similar period (about two years) and in the same currency units.
- Totals are measured over the whole 711-day window, so they mix tenure with value: a household that appears late in the data has less time to accumulate visits and spend and looks lower-value than it may be. Part of segment 2's growth (+27.9% in the last 13 weeks) is this ramp-up, not only real growth. Read total_spend and total_transactions as "over the period", not as a rate.
- "Lapsing Low-Value" describes the median customer of segment 3 (recency 53 days), not every customer in it: a quarter of the segment bought within the last 25 days and a few on the last day. The win-back recommendation therefore targets only the 131 customers absent for more than 90 days, not the whole segment.
