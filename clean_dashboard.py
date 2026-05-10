import pandas as pd
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import plotly.express as px

df = pd.read_excel("renewable_energy_dashboard.xlsx")

app = dash.Dash(__name__)
server = app.server

city_coords = {
    "London": {"lat": 51.5074, "lon": -0.1278},
    "Paris": {"lat": 48.8566, "lon": 2.3522},
    "Madrid": {"lat": 40.4168, "lon": -3.7038},
    "Berlin": {"lat": 52.5200, "lon": 13.4050},
    "Rome": {"lat": 41.9028, "lon": 12.4964}
}

# UI 
app.layout = html.Div([

    html.H1(
        "European Renewable Energy Dashboard",
        style={
            "textAlign": "center",
            "color": "#2E8B57",
            "fontWeight": "bold",
            "marginBottom": "5px"
        }
    ),
    html.P(
        "Note: This dashboard uses mock data. Created by Valeria Cabra.",
        style={
            "textAlign": "center",
            "color": "#666666",  # Gris para que sea discreto
            "fontSize": "14px",
            "fontStyle": "italic",
            "marginBottom": "30px" # Espacio antes de los filtros
        }
    ),


    # FILTERS
    html.Div([

        dcc.Dropdown(
            id="region_filter",
            options=[{"label": c, "value": c} for c in df["Region"].unique()],
            multi=True,
            placeholder="Select Region"
        ),

        dcc.Dropdown(
            id="energy_filter",
            options=[{"label": p, "value": p} for p in df["Energy Source"].unique()],
            multi=True,
            placeholder="Select Energy Source"
        ),

        dcc.RangeSlider(
            id="year_filter",
            min=int(df["Year"].min()),
            max=int(df["Year"].max()),
            value=[int(df["Year"].min()), int(df["Year"].max())],
            marks={int(y): str(int(y)) for y in sorted(df["Year"].unique())},
            step=1
        )

    ], style={"marginBottom": "30px"}),

    # GRID
    html.Div([

        html.Div(
            dcc.Graph(id="map_chart"),
            style={"gridColumn": "span 2"}
        ),

        html.Div(dcc.Graph(id="net_gain_region_chart")),

        html.Div(dcc.Graph(id="energy_gain_chart")),

        html.Div(dcc.Graph(id="funding_cost_chart")),

        html.Div(dcc.Graph(id="funding_margin_chart")),

        html.Div(
            dcc.Graph(id="trend_chart"),
            style={"gridColumn": "span 2"}
        ),

        html.Div(dcc.Graph(id="energy_distribution_chart")),

        html.Div(dcc.Graph(id="region_share_chart")),

        html.Div(
            dcc.Graph(id="gain_heatmap"),
            style={"gridColumn": "span 2"}
        )

    ],
    style={
        "display": "grid",
        "gridTemplateColumns": "repeat(3, 1fr)",
        "gap": "25px"
    })

])

# Create chart functions 

def create_map_chart(dff):

    dff = dff.copy()

    dff["lat"] = dff["Region"].map(lambda x: city_coords[x]["lat"])
    dff["lon"] = dff["Region"].map(lambda x: city_coords[x]["lon"])

    region_gain = dff.groupby(
        ["Region", "lat", "lon"]
    )["Net Gain (£)"].sum().reset_index()

    fig = px.scatter_map(
        region_gain,
        lat="lat",
        lon="lon",
        size="Net Gain (£)",
        size_max=40,
        color="Net Gain (£)",
        hover_name="Region",
        color_continuous_scale="Viridis",
        zoom=3.5,
        center={"lat": 46, "lon": 5}
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=30, b=0),
        title={
            "text": "Net Energy Gain Across Europe",
            "x": 0.5,
            "font": {"color": "#2E8B57", "size": 18}
        }
    )

    return fig


def create_net_gain_region_chart(dff):

    gain_region = dff.groupby("Region").agg({
        "Net Gain (£)": ["sum", "mean"]
    }).reset_index()

    gain_region.columns = [
        "Region",
        "Total Gain",
        "Average Gain"
    ]

    gain_region = gain_region.sort_values(
        by="Total Gain",
        ascending=False
    )

    fig = go.Figure()

    fig.add_bar(
        x=gain_region["Region"],
        y=gain_region["Total Gain"],
        name="Total Net Gain",
        marker_color="#2E8B57"
    )

    fig.add_trace(
        go.Scatter(
            x=gain_region["Region"],
            y=gain_region["Average Gain"],
            name="Average Gain",
            mode="lines+markers",
            yaxis="y2"
        )
    )

    fig.update_layout(
        title={
            "text": "Net Gain by Region",
            "x": 0.5,
            "font": {"color": "#2E8B57", "size": 18}
        },
        yaxis=dict(title="Total Net Gain (£)"),
        yaxis2=dict(
            title="Average Gain (£)",
            overlaying="y",
            side="right"
        )
    )

    return fig


def create_trend_chart(dff):

    trend = dff.groupby(
        ["Year", "Region"]
    )["Net Gain (£)"].sum().reset_index()

    fig = px.line(
        trend,
        x="Year",
        y="Net Gain (£)",
        color="Region",
        markers=True
    )

    fig.update_layout(
        title={
            "text": "Renewable Energy Growth Trends",
            "x": 0.5,
            "font": {"color": "#2E8B57", "size": 18}
        },
        xaxis_title="Year",
        yaxis_title="Net Gain (£)"
    )

    return fig


def create_funding_cost_chart(dff):

    funding_cost = dff.groupby("Region")[
        ["Government Funding (£)", "Maintenance Cost (£)"]
    ].sum().reset_index()

    fig = px.bar(
        funding_cost,
        x="Region",
        y=["Government Funding (£)", "Maintenance Cost (£)"],
        barmode="group"
    )

    fig.update_layout(
        title={
            "text": "Funding vs Maintenance Cost",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        }
    )

    return fig


def create_energy_gain_chart(dff):

    energy_gain = dff.groupby("Energy Source").agg({
        "Net Gain (£)": ["sum", "mean"]
    }).reset_index()

    energy_gain.columns = [
        "Energy Source",
        "Total Gain",
        "Average Gain"
    ]

    fig = go.Figure()

    fig.add_bar(
        x=energy_gain["Energy Source"],
        y=energy_gain["Total Gain"],
        name="Total Gain",
        marker_color="#2E8B57"
    )

    fig.add_trace(
        go.Scatter(
            x=energy_gain["Energy Source"],
            y=energy_gain["Average Gain"],
            mode="lines+markers",
            name="Average Gain",
            yaxis="y2"
        )
    )

    fig.update_layout(
        title={
            "text": "Energy Source Performance",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        },
        yaxis2=dict(
            overlaying="y",
            side="right"
        )
    )

    return fig


def create_energy_distribution_chart(dff):

    energy_mix = dff.groupby(
        "Energy Source"
    )["Energy Output (MWh)"].sum().reset_index()

    fig = px.pie(
        energy_mix,
        names="Energy Source",
        values="Energy Output (MWh)",
        hole=0.5
    )

    fig.update_layout(
        title={
            "text": "Energy Production Mix",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        }
    )

    return fig


def create_region_share_chart(dff):

    region_energy = dff.groupby(
        "Region"
    )["Energy Output (MWh)"].sum().reset_index()

    fig = px.pie(
        region_energy,
        names="Region",
        values="Energy Output (MWh)",
        hole=0.5
    )

    fig.update_traces(textinfo="percent+label")

    fig.update_layout(
        title={
            "text": "Regional Energy Contribution",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        }
    )

    return fig


def create_gain_heatmap(dff):

    heatmap_data = dff.pivot_table(
        values="Net Gain (£)",
        index="Region",
        columns="Energy Source",
        aggfunc="sum"
    )

    fig = px.imshow(
        heatmap_data,
        text_auto=True,
        color_continuous_scale="Viridis"
    )

    fig.update_layout(
        title={
            "text": "Net Gain Heatmap",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        }
    )

    return fig


def create_funding_margin_chart(dff):

    margin_df = dff.groupby("Energy Source").agg({
        "Government Funding (£)": "sum",
        "Net Gain (£)": "sum"
    }).reset_index()

    margin_df["Gain Ratio"] = (
        margin_df["Net Gain (£)"] /
        margin_df["Government Funding (£)"]
    )

    fig = go.Figure()

    fig.add_bar(
        x=margin_df["Energy Source"],
        y=margin_df["Government Funding (£)"],
        name="Funding"
    )

    fig.add_trace(
        go.Scatter(
            x=margin_df["Energy Source"],
            y=margin_df["Gain Ratio"],
            mode="lines+markers",
            name="Gain Ratio",
            yaxis="y2"
        )
    )

    fig.update_layout(
        title={
            "text": "Funding vs Gain Ratio",
            "x": 0.5,
            "font": {"color": "#2E8B57"}
        },
        yaxis2=dict(
            overlaying="y",
            side="right"
        )
    )

    return fig

# Callback 

@app.callback(
    [
        Output("map_chart", "figure"),
        Output("net_gain_region_chart", "figure"),
        Output("energy_gain_chart", "figure"),
        Output("trend_chart", "figure"),
        Output("funding_cost_chart", "figure"),
        Output("funding_margin_chart", "figure"),
        Output("energy_distribution_chart", "figure"),
        Output("region_share_chart", "figure"),
        Output("gain_heatmap", "figure"),
    ],
    [
        Input("region_filter", "value"),
        Input("energy_filter", "value"),
        Input("year_filter", "value")
    ]
)

def update_dashboard(region, energy, year_range):

    dff = df.copy()

    if region:
        dff = dff[dff["Region"].isin(region)]

    if energy:
        dff = dff[dff["Energy Source"].isin(energy)]

    dff = dff[
        (dff["Year"] >= year_range[0]) &
        (dff["Year"] <= year_range[1])
    ]

    return (
        create_map_chart(dff),
        create_net_gain_region_chart(dff),
        create_energy_gain_chart(dff),
        create_trend_chart(dff),
        create_funding_cost_chart(dff),
        create_funding_margin_chart(dff),
        create_energy_distribution_chart(dff),
        create_region_share_chart(dff),
        create_gain_heatmap(dff)
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)

