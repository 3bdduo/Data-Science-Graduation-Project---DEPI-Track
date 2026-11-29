# Needs: pip install pytest streamlit   (run from the project root: pytest streamlit_app/tests)
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_app_runs_without_errors():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert len(at.tabs) == 5


def test_model_tab_predicts_a_segment():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert any("Segment" in s.value for s in at.success)


def test_no_segment_selected_shows_warning():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.multiselect[0].set_value([]).run()
    assert len(at.warning) == 1
