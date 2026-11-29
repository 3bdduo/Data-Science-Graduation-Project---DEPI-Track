Dashboard (Streamlit)
=====================

The dashboard is for stakeholders who want to look at the segments without opening a notebook. Run it from the project root:

    streamlit run streamlit_app/app.py

It has five tabs:

- Overview: KPIs for the selected segments, customers and spend by segment, segment descriptions and the profile table.
- Explore: distribution of any feature by segment, visits against spend, department mix and demographics.
- Customers: search by household key, sort, and download the selected customers as CSV.
- Try the model: predict the segment of a customer from typed values or a real example, see where they sit on the visits and spend chart, run a batch prediction from a CSV, or call the deployed API.
- Recommendations: the business recommendations and the supporting charts.

The segment filter in the sidebar applies to every tab except Try the model.

The code is split so it can be tested: app.py is the Streamlit page, charts.py has the matplotlib charts, and data.py loads the files, with no Streamlit code in the last two. The tests in tests/ run with pytest streamlit_app/tests (needs pip install pytest streamlit).

It reads data/results/customer_segments_results.csv, reports/segment_profiles.csv, reports/business_recommendations.md, the insights figures in reports/figures and models/segment_model.json. After a new clustering run, regenerate them with the notebooks and python api/export_model.py.

To use the API from the Try the model tab, set API_URL (environment variable or Streamlit secret) to the address of the deployed API. The tab then lets you choose between the local model and the API. See docs/deployment/README.md.
