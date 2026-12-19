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

filtered_data = covid_long[
    covid_long["Country/Region"].isin(selected_countries)
]

fig = px.line(
    filtered_data,
    x="Date",
    y=case_type,
    color="Country/Region",
    title=case_type + " Over Time"
)

st.plotly_chart(fig, use_container_width=True)


st.subheader("COVID-19 Data")
st.dataframe(filtered_data)
