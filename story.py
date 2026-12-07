"""The story at the top of the page. Every number is worked out from the data."""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ORANGE, GREY, FAINT, TEXT = "#FFB454", "#5F6E7D", "#2B3642", "#C3CBD3"
BEFORE, AFTER = 2019, 2025


def show_chart(fig, height, key):
    # fixedrange stops the charts from zooming while someone scrolls the page.
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=34, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, size=14), bargap=0.25,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, traceorder="normal"),
    )
    fig.update_xaxes(automargin=True, gridcolor=FAINT, zeroline=False, fixedrange=True)
    fig.update_yaxes(automargin=True, gridcolor=FAINT, zeroline=False, fixedrange=True)
    st.plotly_chart(fig, use_container_width=True, theme=None, key=key,
                    config={"displayModeBar": False})


def dot_map(df, cats, year):
    """Orange dots are cats in one year. Grey dots only show the shape of London."""
    shape = df.sample(5000, random_state=1)
    one_year = cats[cats["year"] == year]
    fig = go.Figure([
        go.Scattergl(x=shape["longitude"], y=shape["latitude"], mode="markers",
                     marker=dict(size=3, color=FAINT), hoverinfo="skip"),
        go.Scattergl(x=one_year["longitude"], y=one_year["latitude"], mode="markers",
                     marker=dict(size=5, color=ORANGE), hoverinfo="skip"),
    ])
    fig.update_layout(showlegend=False)
    fig.update_xaxes(visible=False, range=[-0.54, 0.36])
    # One degree north is about 1.6 times as long as one degree east in London.
    fig.update_yaxes(visible=False, range=[51.27, 51.71], scaleanchor="x", scaleratio=1.6)
    st.subheader(f"{year}: {len(one_year)} cat rescues")
    show_chart(fig, 400, f"dots_{year}")


def show_story(df, nice):
    cats = df[df["animal"] == "Cat"]
    total = df.groupby("year").size()
    cat_total = cats.groupby("year").size()
    quiet = total.loc[2009:BEFORE]
    extra_cats = cat_total[AFTER] - cat_total[BEFORE]
    share = extra_cats / (total[AFTER] - total[BEFORE])

    _, text, _ = st.columns([1, 4, 1])
    with text:
        st.markdown(
            f'<div class="hero">In {AFTER}, London firefighters went out to help a cat '
            f'<span>{cat_total[AFTER]} times</span></div>'
            f'<div class="lead">Six years earlier it was {cat_total[BEFORE]}. '
            'This is what their records show.</div>',
            unsafe_allow_html=True,
        )
        st.markdown("[Skip to the interactive map](#explore-the-map)")

        st.header("For ten years, not much changed")
        st.write(
            f"From 2009 to {BEFORE} the London Fire Brigade attended between {quiet.min()} and "
            f"{quiet.max()} animal rescues a year. Then the number went up every year, to "
            f"{total[AFTER]:,} in {AFTER}. Cats are {share:.0%} of that increase."
        )
        years = list(range(2009, AFTER + 1))
        fig = go.Figure([
            go.Bar(x=years, y=[int(cat_total[y]) for y in years], name="Cats",
                   marker_color=ORANGE),
            go.Bar(x=years, y=[int(total[y] - cat_total[y]) for y in years],
                   name="All other animals", marker_color=GREY),
        ])
        fig.update_layout(barmode="stack")
        fig.update_xaxes(dtick=2)
        show_chart(fig, 360, "by_year")
        ten_months = df[df["incident_date"].dt.month <= 10].groupby("year").size()
        st.caption(
            "2026 is not in the chart because the data ends in October. January to October 2026 "
            f"had {ten_months[2026]:,} rescues. The same months of 2025 had {ten_months[2025]:,}."
        )

    _, wide, _ = st.columns([1, 10, 1])
    with wide:
        st.header("It happened all over the city")
        left, right = st.columns(2, gap="large")
        with left:
            dot_map(df, cats, BEFORE)
        with right:
            dot_map(df, cats, AFTER)
        st.caption("Orange: cat rescues in that year. Grey: a sample of all rescues since 2009.")

    _, text, _ = st.columns([1, 4, 1])
    with text:
        kinds = {
            "Animal rescue from height": "From height",
            "Other animal assistance": "Other help",
            "Animal rescue from below ground": "From below ground",
            "Animal rescue from water": "From water",
        }
        table = pd.crosstab(cats["RescueType"], cats["year"])
        table = table.reindex(list(kinds)).fillna(0).astype(int)
        up_before, up_after = table.loc["Animal rescue from height", [BEFORE, AFTER]]
        st.header("Many of them were stuck somewhere high")
        st.write(
            f"Rescues of cats from height went from {up_before} to {up_after}. That is "
            f"{(up_after - up_before) / extra_cats:.0%} of the extra cat rescues."
        )
        fig = go.Figure([
            go.Bar(y=list(kinds.values())[::-1], x=table[year][::-1].tolist(), name=str(year),
                   orientation="h", marker_color=color, text=table[year][::-1].tolist(),
                   textposition="outside", cliponaxis=False)
            for year, color in [(AFTER, ORANGE), (BEFORE, GREY)]
        ])
        fig.update_layout(barmode="group")
        show_chart(fig, 320, "by_type")

        people = pd.read_csv(
            Path(__file__).parent / "data" / "population_mid2025.csv", index_col="borough"
        )["population"]
        recent = df[df["year"].between(2023, 2025)].groupby("borough").size() / 3
        per_10k = (recent / people * 10_000).dropna().drop("City Of London").sort_values()
        busiest = recent.drop("City Of London").idxmax()
        rank = int(per_10k.rank(ascending=False)[busiest])
        st.header(f"{nice(busiest)} has the most rescues, but also a lot of people")
        st.write(
            f"That is for all animals, from 2023 to 2025. Divided by the number of residents, "
            f"{nice(busiest)} drops to number {rank} of 32. {nice(per_10k.index[-1])} comes first, "
            f"with {per_10k.iloc[-1]:.1f} rescues a year for every 10,000 residents."
        )
        few = pd.concat([per_10k.iloc[:5], per_10k.loc[[busiest]], per_10k.iloc[-5:]])
        few = few[~few.index.duplicated()].sort_values()
        fig = go.Figure(go.Bar(
            x=few.round(2).tolist(), y=[nice(b) for b in few.index], orientation="h",
            marker_color=[ORANGE if b == busiest else GREY for b in few.index],
            text=[f"{v:.1f}" for v in few], textposition="outside", cliponaxis=False,
        ))
        show_chart(fig, 400, "per_person")
        st.caption(
            f"Rescues a year for every 10,000 residents: the five highest, {nice(busiest)} and "
            "the five lowest. The City of London is left out because few people live there. "
            "Population: mid-2025, Office for National Statistics, via citypopulation.de."
        )

        cost = df.groupby("year")["NotionalCost"].sum()
        st.header("What the records do not say")
        st.write(
            "They do not explain why this happened. There could be more cats in London, or people "
            "could be calling the fire brigade sooner than before. To find out, I would need data "
            "on pet ownership and on calls to animal charities."
        )
        st.write(
            f"The brigade's own cost estimate for animal rescues went from about "
            f"£{round(cost[BEFORE], -3):,.0f} to £{round(cost[AFTER], -3):,.0f}. Part of that is "
            "a higher hourly rate, so it is not only because of more rescues."
        )
