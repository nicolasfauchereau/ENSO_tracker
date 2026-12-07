import pandas as pd
from datawrapper import Datawrapper

# ============================================================
# CONFIGURATION
# ============================================================

API_TOKEN = "YOUR_DATAWRAPPER_TOKEN"

CSV_FILE = "oni_events.csv"

TITLE = "El Niño strength tracker"
SUBTITLE = "Sea surface temperature anomaly (°C)"

SOURCE = (
    "Earth Sciences New Zealand, Relative Oceanic Niño 3.4 Index, "
    "calculated using daily OISST v2.1 data."
)

CURRENT_EVENT = "2026/27"

# ============================================================
# READ CSV
# ============================================================

raw = pd.read_csv(CSV_FILE)

columns = list(raw.columns)

events = []

# Expected pattern:
# time | event | DOY | time | event | DOY | ...

for i in range(0, len(columns), 3):

    time_col = columns[i]
    value_col = columns[i + 1]
    doy_col = columns[i + 2]

    events.append(
        {
            "event": value_col,
            "value": value_col,
            "doy": doy_col,
        }
    )

# ============================================================
# BUILD DATAWRAPPER TABLE
# ============================================================

plot_df = pd.DataFrame()

plot_df["DOY"] = raw[events[0]["doy"]]

for event in events:
    plot_df[event["event"]] = raw[event["value"]]

# Datawrapper wants a tidy rectangular table
plot_df = plot_df.dropna(how="all")

# ============================================================
# CREATE CHART
# ============================================================

dw = Datawrapper(access_token=API_TOKEN)

chart = dw.create_chart(
    title=TITLE,
    chart_type="d3-lines"
)

chart_id = chart["id"]

print(f"Created chart: {chart_id}")

# ============================================================
# UPLOAD DATA
# ============================================================

dw.add_data(chart_id, plot_df)

# ============================================================
# COLORS
# ============================================================

colors = {}

for event in plot_df.columns[1:]:

    if event == CURRENT_EVENT:
        colors[event] = "#c41220"
    elif event == "2015/16":
        colors[event] = "#1f5ba8"
    elif event == "1997/98":
        colors[event] = "#78a8df"
    elif event == "1991/92":
        colors[event] = "#3f4752"
    elif event == "1982/83":
        colors[event] = "#b7c4d1"
    else:
        colors[event] = "#999999"

# ============================================================
# FIND LAST VALID POINT OF CURRENT EVENT
# ============================================================

latest_series = plot_df[CURRENT_EVENT].dropna()

last_row = latest_series.index.max()

annotation_x = int(plot_df.loc[last_row, "DOY"])
annotation_y = float(plot_df.loc[last_row, CURRENT_EVENT])

# ============================================================
# METADATA / FORMATTING
# ============================================================

metadata = {
    "describe": {
        "intro": SUBTITLE,
        "source-name": SOURCE
    },

    "visualize": {

        "legend-position": "top",

        "custom-colors": colors,

        "direct-labeling": False,

        "y-grid": True,
        "x-grid": False,

        "ymin": -1,
        "ymax": 3,

        "baselines": [
            {
                "value": 0,
                "color": "#333333",
                "width": 1
            }
        ],

        "show-zero-hline": True
    },

    "annotate": {
        "notes": [
            {
                "type": "point",
                "x": annotation_x,
                "y": annotation_y,
                "text": f"{CURRENT_EVENT} (latest)"
            }
        ]
    }
}

dw.update_metadata(chart_id, metadata)

# ============================================================
# PUBLISH
# ============================================================

dw.publish_chart(chart_id)

print(
    f"https://datawrapper.dwcdn.net/{chart_id}/"
)

print("Done.")

