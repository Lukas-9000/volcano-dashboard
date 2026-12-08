import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from copy import deepcopy

st.set_page_config(
    page_title="Volcanoes of the World",
    page_icon="🌋",
    layout="wide"
)

vdf = pd.read_csv("volcano_ds_pop.csv") # vdf - volcanoes_df
vdf.columns = vdf.columns.str.strip().str.lower() # simplifying the column names for ease of use

st.title("🌋 Volcanoes of the World", text_alignment="center")
st.subheader("An interactive exploration of global volcanism", text_alignment="center")

# Layout:

def layout():

    # Summary of the DataFrame, 4 columns, top of the page, first part

    cola, colb, colc, cold = st.columns(4)

    cola.metric("Volcanoes", len(vdf))
    colb.metric("Countries", vdf["country"].nunique())
    colc.metric("Regions", vdf["region"].nunique())
    cold.metric("Maxiumum elevation", f"{round(vdf["elev"].max())} m")

    st.divider()

    # Distribution, maps, 2 columns, second part

    st.header("Global distribution of volcanoes:")

    col1, col2 = st.columns(2)

    col1.subheader("Volcanoes per country")
    col2.subheader("Volcano locations and status")

    st.divider()

    # Characteristics, graphs, 2 columns third part

    st.header("Volcano characteristics:")

    col3, col4 = st.columns(2)

    col3.subheader("Top 10 volcanic countries")
    col4.subheader("Elevation vs. volcanic status")

    st.divider()

    # Further characteristics/facts, 2 columns, fourth part

    st.header("Further exploration:")

    col5, col6 = st.columns(2)

    col5.subheader("Highest volcanoes")
    col6.subheader("Volcano types by region")

    st.divider()

    # Raw data

    st.expander("The raw dataset:").dataframe(vdf)

    return col1, col2, col3, col4, col5, col6

col1, col2, col3, col4, col5, col6 = layout()

# Graphs, maps

PLOT_HEIGHT = 700

def country_map():

    geojson = pd.read_json("countries.geojson", typ="series").to_dict()
    country_count = vdf["country"].value_counts().reset_index()
    country_count["country"] = country_count["country"].replace({
        "United States": "United States of America",
        "Tanzania": "United Republic of Tanzania",
        "Sao Tome & Principe": "Sao Tome and Principe",
        "Wallis & Futuna": "Wallis and Futuna"
    })
    fig = px.choropleth_map(
        country_count,
        geojson=geojson,
        locations="country",
        featureidkey="properties.ADMIN",
        color="count",
        color_continuous_scale="Hot",
        map_style="carto-darkmatter",
        zoom=1,
        center={"lat": 20, "lon": 0}
    )
    fig.update_layout(height=PLOT_HEIGHT, margin=dict(l=0, r=0, t=0, b=0))
    return fig

def volcano_location():

    fig = px.scatter_geo(
    vdf,
    lat="latitude",
    lon="longitude",
    color="status",
    hover_name="volcano name",
    hover_data=["country", "type", "elev"],
    projection="orthographic",
    template="plotly_dark",
    )
    fig.update_layout(title_x=0.5, height=PLOT_HEIGHT, margin=dict(l=0, r=0, t=0, b=0))

    return fig

def top10():
    top10_df = vdf["country"].value_counts().head(10).reset_index()

    fig = px.bar(
        top10_df,
        x="count",
        y="country",
        orientation="h",
        color="count",
        color_continuous_scale="hot",
        text="count"
    )
    fig.update_yaxes(autorange="reversed")

    fig.update_layout(
        height=PLOT_HEIGHT,
        xaxis_title="Number of volcanoes",
        yaxis_title="Country",
        coloraxis_showscale=False
    )
    return fig

def elevation_activity():
    fig = px.violin(
        vdf,
        x="status",
        y="elev",
        color="status",
        box=True,   # boxplots
        points="all",  # all points (volcanoes)
        hover_name="volcano name",
        hover_data=["country", "type"]
    )
    fig.update_layout(
        height=PLOT_HEIGHT,
        xaxis_title="Volcanic status",
        yaxis_title="Elevation [m]",
        showlegend=False  # otherwise to much stuff on screen
    )
    return fig

def type_region():

    fig = px.treemap(
        vdf,
        path=["region", "country", "type"],  # hierarchy of the treemap
        color="region",
        color_discrete_sequence=px.colors.qualitative.Dark24,
        hover_data=["region", "country"]
        )
    fig.update_layout(
        height=PLOT_HEIGHT,
        margin=dict(l=10, r=0, t=0, b=0)
    )

    return fig

def highest():

    # One volcano is occuring twice in the list:
    highest_df = vdf.drop_duplicates(subset="volcano name").sort_values("elev", ascending=False).head(10)

    fig = px.bar(
        highest_df,
        x="volcano name",
        y="elev",
        color="elev",
        color_continuous_scale="Hot",
        text="elev",
        hover_data=["country", "type", "status"],
        height=PLOT_HEIGHT,
        labels={"elev": "Elevation [m]", "volcano name": "Volcano"}
    )
    fig.update_layout(coloraxis_showscale=False)

    return fig

col1.plotly_chart(country_map())
col2.plotly_chart(volcano_location())
col3.plotly_chart(top10())
col4.plotly_chart(elevation_activity())
col5.plotly_chart(highest())
col6.plotly_chart(type_region())