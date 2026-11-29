import pandas as pd
from sqlalchemy import create_engine

from config import DATABASE, HOST, PASSWORD, USER

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}/{DATABASE}")


def load_data():
    """customer_view as a DataFrame."""
    return pd.read_sql("SELECT * FROM customer_view", engine)


def load_department_view():
    """customer_department_view as a DataFrame."""
    return pd.read_sql("SELECT * FROM customer_department_view", engine)
