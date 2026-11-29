import matplotlib.pyplot as plt

from streamlit_app import charts, data

res = data.load_results()
names = data.segment_names(res)
ALL = set(names)


def test_every_chart_builds():
    for fig in (charts.share_chart(res, ALL, names),
                charts.dept_chart(res, ALL, names),
                charts.scatter_chart(res, ALL, names, {"total_transactions": 100, "total_spend": 3000}),
                charts.distribution_chart(res, ALL, names, "total_spend", True),
                charts.demographics_chart(res, ALL, names, "age_desc")):
        assert fig is not None
        plt.close(fig)


def test_demographics_empty_for_segment_without_data():
    assert charts.demographics_chart(res, {3}, names, "age_desc") is None


def test_category_order():
    cats = sorted(["65+", "19-24", "25-34"], key=charts._category_order)
    assert cats == ["19-24", "25-34", "65+"]
