# filter.py - Handles filtering of the cleaned data

import pandas as pd  # Work with tabular data
import streamlit as st  # Build the sidebar widgets


def filter_data(df, regions=None, countries=None, start_date=None, end_date=None):
    """Return the rows that match the filters. An empty filter means 'all'."""
    # Start with every row selected, then narrow it down
    mask = pd.Series(True, index=df.index)

    if regions:
        mask &= df["WHO_region"].isin(regions)
    if countries:
        mask &= df["Country"].isin(countries)
    if start_date:
        mask &= pd.to_datetime(df["Date_reported"]) >= pd.to_datetime(start_date)
    if end_date:
        mask &= pd.to_datetime(df["Date_reported"]) <= pd.to_datetime(end_date)

    return df[mask]


def sidebar_filters(df):
    """Show the filters in the sidebar and return the filtered data."""
    # Work on a copy and turn the date text into real dates
    df = df.copy()
    df["Date_reported"] = pd.to_datetime(df["Date_reported"])

    st.sidebar.header("Filters")

    # Region filter
    regions = st.sidebar.multiselect(
        "WHO Region", sorted(df["WHO_region"].dropna().unique())
    )

    # Country filter: only countries from the selected regions
    region_df = filter_data(df, regions=regions)
    countries = st.sidebar.multiselect(
        "Country", sorted(region_df["Country"].dropna().unique())
    )

    # Date range filter
    min_date = df["Date_reported"].min().date()
    max_date = df["Date_reported"].max().date()
    dates = st.sidebar.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    # While the user is still picking, only one date is returned
    start_date = dates[0] if len(dates) > 0 else min_date
    end_date = dates[1] if len(dates) > 1 else max_date

    return filter_data(df, regions, countries, start_date, end_date)