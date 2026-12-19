import pandas as pd

url = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"


covid = pd.read_csv(url)


date_columns = covid.columns[4:]


covid = covid.groupby("Country/Region")[date_columns].sum()

covid = covid.reset_index().copy()

covid_long = covid.melt(
    id_vars="Country/Region",
    var_name="Date",
    value_name="Cumulative Cases"
)

covid_long["Date"] = pd.to_datetime(
    covid_long["Date"], format="%m/%d/%y"
)


covid_long = covid_long.sort_values(
    ["Country/Region", "Date"]
)

covid_long["Daily Cases"] = (
    covid_long.groupby("Country/Region")["Cumulative Cases"]
    .diff()
)

covid_long["Daily Cases"] = covid_long["Daily Cases"].fillna(
    covid_long["Cumulative Cases"]
)
import streamlit as st
import plotly.express as px


st.title("COVID-19 Global Trends Dashboard")

st.write(
    "Explore historical COVID-19 confirmed cases "
    "across countries from January 2020 to March 2023."
)


countries = sorted(covid_long["Country/Region"].unique())

selected_countries = st.multiselect(
    "Select countries",
    countries,
    default=["India", "US"]
)

case_type = st.radio(
    "Select case count type",
    ["Daily Cases", "Cumulative Cases"],
    horizontal=True
)

# Date range selection
min_date = covid_long["Date"].min().date()
max_date = covid_long["Date"].max().date()

selected_dates = st.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:
    filtered_data = covid_long[
        (covid_long["Country/Region"].isin(selected_countries)) &
        (covid_long["Date"].dt.date >= selected_dates[0]) &
        (covid_long["Date"].dt.date <= selected_dates[1])
    ]
else:
    filtered_data = covid_long[
        covid_long["Country/Region"].isin(selected_countries)
    ]

st.subheader("Country Summary")

if not filtered_data.empty:
    summary = []

    for country in selected_countries:
        country_data = filtered_data[
            filtered_data["Country/Region"] == country
        ]

        if not country_data.empty:
            latest_total = country_data.sort_values("Date")[
                "Cumulative Cases"
            ].iloc[-1]

            peak_index = country_data["Daily Cases"].idxmax()
            peak_cases = country_data.loc[peak_index, "Daily Cases"]
            peak_date = country_data.loc[peak_index, "Date"]

            summary.append({
                "Country": country,
                "Cumulative Cases": int(latest_total),
                "Peak Daily Cases": int(peak_cases),
                "Peak Date": peak_date.strftime("%Y-%m-%d")
            })

    st.dataframe(summary, use_container_width=True)

fig = px.line(
    filtered_data,
    x="Date",
    y=case_type,
    color="Country/Region",
    title=case_type + " Over Time"
)

st.plotly_chart(fig, use_container_width=True)

st.info(
    "Note: Daily cases are calculated as the difference between consecutive cumulative case counts. Negative values may occur because of retrospective corrections in historical reporting."
)
st.subheader("COVID-19 Data")
st.dataframe(filtered_data)
