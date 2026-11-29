K-Means clustering
==================

Notebook: notebooks/03_clustering.ipynb. Run it from the notebooks folder, top to bottom. It reads data/features/features_clustering.csv and rfm_segments.csv, plus the two SQL exports to build the full results file.


Method
------

Features are recency, total_transactions and total_spend (the choice is explained in docs/eda_features/README.md), transformed with log1p and StandardScaler.

Before settling on this, we ran experiments for 6 candidate feature sets, each with and without the log, for K = 2 to 8, and recorded inertia, silhouette, Davies-Bouldin, Calinski-Harabasz and the size of the smallest cluster (data/results/experiments_summary.csv).

Why the log. Without it, the silhouette looks better. For the RFM set it is 0.56 at K = 3 and 0.43 at K = 4, against 0.33 and 0.32 with the log. But without the log the smallest cluster has only 24 to 73 customers (under 3%) for K = 3 to 6: a few customers with huge values form their own cluster and the silhouette goes up because of them, not because the rest of the customers are split well. With the log the smallest cluster is 401 customers or more up to K = 4. An earlier run on raw skewed features had the same problem, with a K = 3 silhouette of 0.36 that came from one cluster of 76 extreme customers.

Stability. For each K we measured the adjusted Rand index (ARI) between the main solution and solutions from 20 different seeds, and from 20 random samples of 80% of the customers. For K = 4 the ARI is 0.95 across seeds and 0.91 across subsamples.

Choosing K. There is no elbow: the inertia falls gradually, which tells us customers sit on a continuous range and K cannot come from the elbow alone. So we wrote the rule down in the notebook before looking at the final result:

- K between 3 and 6. Campaigns need at least 3 segments and more than 6 is hard to act on.
- Smallest cluster at least 5% of customers (125).
- Silhouette no more than 0.02 below the best in that range.
- Subsample ARI of at least 0.9.
- From the K values that pass, take the largest one, because it gives marketing more detail.

K = 3 and K = 4 pass. K = 5 fails (silhouette 0.294, subsample ARI 0.889). K = 4 wins: its silhouette is only 0.009 below K = 3 (0.318 against 0.327), the smallest cluster has 401 customers, and it splits the active customers into three value levels instead of one large group. K = 2 has the best silhouette (0.42) but is too coarse for the campaigns.

The final model is one scikit-learn pipeline (log, scaler, KMeans with K = 4, random_state 42, n_init 20), so a new customer can be passed in with the original values. Cluster numbers are re-ordered so that 0 has the highest median spend. The pipeline returns the raw KMeans label, so it has to be mapped with the same ordering (the relabel step in section 11 of the notebook). For existing customers, just use customer_clusters.csv.


The four segments
-----------------

Medians per segment:

- 0, Loyal High-Value: 887 customers (35%), 67% of spend, recency 2 days, 146 visits, spend 4,712.
- 1, Mid-Value, Cooling: 688 customers (28%), 22% of spend, recency 18 days, 65 visits, spend 2,025.
- 2, Recent Low-Mid Value: 515 customers (21%), 9% of spend, recency 3 days, 49 visits, spend 1,155.
- 3, Lapsing Low-Value: 410 customers (16%), 2% of spend, recency 53 days, 16 visits, spend 320.

The names come from these numbers and were checked later against the spend trend (see docs/insights/README.md). We avoided a name like "Churned" for the lowest group on purpose: the segment is defined by low activity and a longer gap, and the trend analysis is what tells us whether customers are really leaving.

Quality: silhouette 0.318, Davies-Bouldin 1.03, smallest cluster 410, subsample ARI 0.91. In the PCA plot the first component explains 76% of the variance and the clusters line up one after another along it. That is the activity level, so the clusters are slices of a continuum and not separate islands.

Comparison with RFM rules: cluster 0 is 81% Champions, cluster 3 is 97% Low Activity, cluster 1 is mostly Low Activity (58%) and Loyal (22%), and cluster 2 is mostly Recent Light Buyers (64%). The two methods agree broadly but not exactly, because RFM uses quartile scores and K-Means uses the actual values.


Outputs
-------

- data/results/customer_clusters.csv: household_key, cluster, segment_name.
- data/results/customer_segments_results.csv: one row per customer with all features, department shares, demographics, cluster and segment name.
- data/results/centroids.csv: mean of each feature per cluster in original units.
- data/results/experiments_summary.csv: every experiment.
- models/kmeans_pipeline.pkl and models/selected_features.json.
- reports/figures: k_selection.png, pca_clusters.png, cluster_profiles.png, segments_summary_chart.png.


Limits
------

Only three features drive the clusters. Coupons, departments and demographics describe the segments but do not build them. Silhouette is about 0.32, so neighboring segments overlap: segments 1 and 2 have the lowest average silhouette (0.28 and 0.27) and 7% of segment 3 is closer to another segment. The features are measured over the whole 711 days, so a customer who joined late can look less active than they are. Demographics exist for 801 customers only.
