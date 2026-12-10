"""Step 7: one Plotly chart from the query results (results/04_*.csv). Writes HTML (interactive) + PNG."""
import pandas as pd
import plotly.graph_objects as go

df = pd.read_csv("results/04_readmission_by_prior_inpatient.csv", dtype={"prior_inpatient": str})
overall = 11.39  # overall 30-day readmission rate on the clean data (%)

fig = go.Figure(go.Bar(
    x=df["prior_inpatient"], y=df["readmit_pct"],
    marker=dict(color="#257de0", cornerradius=4),
    text=[f"{v:.1f}%" for v in df["readmit_pct"]], textposition="outside",
    textfont=dict(color="#191919", size=13),
    customdata=df[["encounters", "lift_vs_overall"]],
    hovertemplate="Prior inpatient visits: %{x}<br>Readmit <30d: %{y:.1f}%"
                  "<br>Encounters: %{customdata[0]:,}<br>Lift vs overall: %{customdata[1]}x<extra></extra>",
))
fig.add_hline(y=overall, line=dict(color="#666666", width=1.5, dash="dash"),
              annotation_text=f"Overall {overall:.1f}%", annotation_position="top left",
              annotation_font=dict(color="#666666", size=12))
fig.update_layout(
    title=dict(text="30-day readmission rate by inpatient visits in prior year<br>"
                    "<sup>99,343 diabetic encounters, 130 US hospitals, 1999-2008 (UCI)</sup>",
               font=dict(color="#191919", size=16)),
    xaxis=dict(title="Inpatient visits in the prior year", type="category", color="#666666"),
    yaxis=dict(title="Readmitted within 30 days (%)", range=[0, 36], gridcolor="#efefef",
               color="#666666", ticksuffix="%"),
    plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", bargap=0.35,
    width=720, height=440, margin=dict(l=70, r=30, t=80, b=60), showlegend=False,
)
fig.write_html("charts/readmission_by_prior_inpatient.html", include_plotlyjs="cdn")
fig.write_image("charts/readmission_by_prior_inpatient.png", scale=2)
print("charts written")
