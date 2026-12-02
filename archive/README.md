Archive of outdated files
=========================

These files come from an earlier draft of the project and are kept for
reference only. They are NOT the current results.

- Customer_segmentation.ipynb: an early one-off notebook. It reads a
  `quantity_clean` column that the current cleaning script
  (scripts/clean_data.py) no longer produces, so it fails if run, and it
  uses four features (Recency, Frequency, Monetary, Total_Quantity)
  instead of the final three. The current pipeline is in notebooks/02-04.
- customer_segments_results.csv: the output of that draft, with the old
  segment names (Champions (VIP), Loyal Customers, Occasional Buyers,
  At Risk / Inactive) and slightly different numbers from an earlier
  cleaning version (for example, household 1 total spend 4,330.16 here
  against 4,310.16 in the current results).

The current results are in data/results/customer_segments_results.csv
and data/results/customer_clusters.csv.
