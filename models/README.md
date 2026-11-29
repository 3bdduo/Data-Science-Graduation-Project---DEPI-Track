Model card
==========

The model assigns a customer to one of 4 behavioral segments using three numbers: recency (days since the last purchase), total_transactions (number of visits) and total_spend.

Algorithm: K-Means with K = 4 (random_state 42, n_init 20). Preprocessing is log1p on every feature, then StandardScaler. It was trained on the 2,500 customers of the Dunnhumby "The Complete Journey" data, 711 days, with fuel, coupons and store supplies excluded. Selected with silhouette 0.32, smallest segment 410 customers and subsample ARI 0.91. How and why is in docs/kmeans/README.md.


Files
-----

kmeans_pipeline.pkl is the scikit-learn pipeline (log, scaler, KMeans). Its cluster numbers are the raw KMeans labels.

selected_features.json holds the features, K, the cluster order and the segment names.

segment_model.json is the same model as plain numbers: scaler mean and scale, cluster centers and one example customer per segment. Its cluster numbers follow the results files (0 is the highest median spend), not the raw labels of the pickle. The API, the dashboard and the website use this file, with numpy only. Create it again after a new clustering run with python api/export_model.py.


Segments
--------

0 Loyal High-Value, 1 Mid-Value Cooling, 2 Recent Low-Mid Value, 3 Lapsing Low-Value.


Limits
------

- The segments are defined by activity level only. Coupons, departments and demographics do not drive them.
- Silhouette is 0.32 and neighboring segments overlap. The border_distance value in the API response shows how close a customer is to the border with the second closest segment.
- Inputs must be measured like the training data: recency and visits over a similar period (about two years) and total spend in the same currency units. Customers with a different observation window are not comparable.
- The model does not update itself. Retrain it when customer behavior changes.
