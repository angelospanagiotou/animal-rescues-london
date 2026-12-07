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

    people = pd.read_csv(
        Path(__file__).parent / "data" / "population_mid2025.csv", index_col="borough"
    )["population"]

    _, text, _ = st.columns([1, 4, 1])
    with text:
        st.markdown(
            f'<div class="hero">In {AFTER}, London firefighters went out to help a cat '
            f'<span>{cat_total[AFTER]} times</span></div>'
            f'<div class="lead">In {BEFORE} it was {cat_total[BEFORE]}.</div>',
            unsafe_allow_html=True,
        )
        st.write(
            "I went through the fire brigade's records, from 2009 to October 2026, to see what "
            "changed."
        )
        st.markdown("[Go straight to the map](#explore-the-map)")

        st.header(f"Steady until {BEFORE}")
        st.write(
            f"Between 2009 and {BEFORE} the fire brigade attended {quiet.min()} animal rescues in "
            f"the quietest year and {quiet.max()} in the busiest. Since then it has gone up every "
            f"year. The total for {AFTER} was {total[AFTER]:,}, and cats are {share:.0%} of the "
            "increase."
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
            f"I left out 2026 because the data stops in October. It had {ten_months[2026]:,} rescues "
            f"by then, compared with {ten_months[2025]:,} in the same ten months of 2025."
        )

    _, wide, _ = st.columns([1, 10, 1])
    with wide:
        by_borough = pd.crosstab(cats["borough"], cats["year"])[[BEFORE, AFTER]]
        by_borough = by_borough.reindex(people.index.drop("City Of London")).fillna(0).astype(int)
        flat = by_borough[by_borough[AFTER] <= by_borough[BEFORE]].index
        st.header("Almost every borough went up")
        if len(flat) == 1:
            st.write(
                f"The exception is {nice(flat[0])}, with {by_borough.loc[flat[0], AFTER]} cat "
                "rescues in both years."
            )
        left, right = st.columns(2, gap="large")
        with left:
            dot_map(df, cats, BEFORE)
        with right:
            dot_map(df, cats, AFTER)
        st.caption("Orange dots are cat rescues. The grey ones are a sample of all rescues since 2009.")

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
        high = cats[(cats["year"] == AFTER) & (cats["RescueType"] == "Animal rescue from height")]
        homes = int((high["PlaceType"] == "Dwelling").sum())
        st.header("Cats stuck high up")
        st.write(
            f"Rescues from height grew the most, from {up_before} to {up_after}. In {homes} of "
            f"those {up_after} the place was recorded as a house or a flat. The rest were mostly "
            "outdoors, in trees, gardens and parks."
        )
        fig = go.Figure([
            go.Bar(y=list(kinds.values())[::-1], x=table[year][::-1].tolist(), name=str(year),
                   orientation="h", marker_color=color, text=table[year][::-1].tolist(),
                   textposition="outside", cliponaxis=False)
            for year, color in [(AFTER, ORANGE), (BEFORE, GREY)]
        ])
        fig.update_layout(barmode="group")
        show_chart(fig, 320, "by_type")

        recent = df[df["year"].between(2023, 2025)].groupby("borough").size() / 3
        per_10k = (recent / people * 10_000).dropna().drop("City Of London").sort_values()
        busiest = recent.drop("City Of London").idxmax()
        rank = int(per_10k.rank(ascending=False)[busiest])
        st.header("Rescues per resident")
        st.write(
            f"This one is for all animals, averaged over 2023 to 2025. {nice(busiest)} had the "
            f"most rescues, but over {people[busiest] // 100_000 * 100_000:,} people live there. "
            f"Per resident it's number {rank} out of 32. {nice(per_10k.index[-1])} is first, with "
            f"{per_10k.iloc[-1]:.1f} a year for every 10,000 people."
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
            f"The five highest, {nice(busiest)}, and the five lowest. I left out the City of London "
            "because so few people live there. Population is the ONS estimate for mid-2025, taken "
            "from citypopulation.de."
        )

        cost = df.groupby("year")["NotionalCost"].sum()
        st.header("What I don't know")
        st.write(
            "Why it happened. Maybe there are more cats, or maybe people call the fire brigade "
            "now when they used to call a charity. The records don't cover that."
        )
        st.write(
            "The fire brigade puts an estimated cost on each call. For all animal rescues that "
            f"came to about £{round(cost[BEFORE], -3):,.0f} in {BEFORE} and "
            f"£{round(cost[AFTER], -3):,.0f} in {AFTER}, but they also raised the hourly rate "
            "they use in those years."
        )
