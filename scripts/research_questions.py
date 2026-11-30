"""The ten faculty-required questions and their reproducible evidence."""

from dataclasses import dataclass

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import linregress, spearmanr, wilcoxon

from scripts import loaders
from scripts.research_statistics import mpi_headcounts

STAGES = ["Primary", "Upper Primary", "Secondary"]
RETENTION = ["Primary", "Elementary", "Secondary", "Higher Secondary"]
TRANSITIONS = ["Primary to Upper Primary", "Upper Primary to Secondary", "Secondary to Higher Secondary"]
ALL = "All Managements"
GOV = "Government"
PALETTE = ["#38bdf8", "#2dd4bf", "#a5b4fc", "#fbbf24"]


@dataclass(frozen=True)
class Question:
    title: str
    objective: str
    dataset: str
    scope: str
    method: str
    limitation: str
    chart: str


QUESTIONS = (
    Question("How did national secondary dropout evolve within comparable reporting periods?",
             "Separate changes in the published series from changes in reporting methods.", "app_national_rates.csv", ALL,
             "Select national Secondary rates for Total gender and All Categories. Split by reporting series.",
             "The 2022–23 boundary is not comparable. The 2025–26 endpoint is shown separately because extract coverage varies.", "Segmented trend"),
    Question("How consistently did dropout increase across the three standard stages within states and UTs?",
             "Test whether the national stage pattern also describes individual jurisdictions.", "app_dropout.csv", ALL,
             "Keep Total gender and All Categories. Pair three standard stage rates by jurisdiction and year.",
             "Stages represent different cohorts. NEP-only stage bins are excluded.", "Jurisdiction-by-stage heatmap"),
    Question("Which jurisdictions had unusually high or low secondary dropout relative to the state distribution?",
             "Separate distributional outliers from ordinary high or low ranks.", "app_dropout.csv", ALL,
             "Use Total and All Categories. Obtain Q1 and Q3, and flag observations outside Tukey's 1.5×IQR fences.",
             "The reference is an unweighted distribution of reporting jurisdictions. A flag is descriptive.", "Ranked dot plot with IQR and fences"),
    Question("Which jurisdictions had the largest secondary dropout gender gaps, and in which direction?",
             "Identify jurisdictions where the sign or size of the gap deserves closer examination.", "app_dropout.csv", ALL,
             "Pair Boys and Girls within jurisdiction and year for All Categories. Use boys minus girls.",
             "The paired comparison gives equal weight to jurisdictions. Differences alone cannot explain causes.", "Diverging horizontal bars"),
    Question("How did the primary-to-higher-secondary retention gap vary across reporting jurisdictions?",
             "Measure how much published retention profiles vary across education stages.", "app_retention.csv", ALL,
             "Pair published Primary and Higher Secondary rates within jurisdiction, year and scope. Use primary minus higher secondary.",
             "These are cumulative reported measures for different cohorts. Their gap is not individual attrition.", "Dumbbell chart"),
    Question("Which transition was most often the lowest reported progression point within jurisdictions?",
             "Identify the recurring progression bottleneck and its exceptions.", "app_transition.csv", ALL,
             "Pair all three standard transitions per jurisdiction for Total and All Categories. Count joint minima and report medians.",
             "Ties count for each tied stage. Results are descriptive and unweighted.", "Box plots and jurisdiction minima"),
    Question("To what extent was multidimensional poverty associated with secondary dropout across jurisdictions?",
             "Measure the direction and size of association across jurisdictions.", "app_dropout.csv + app_mpi.csv", ALL,
             "Match 2020–21 Total secondary dropout to one NFHS-5 overall headcount per jurisdiction. Compute Spearman and descriptive OLS.",
             "This exploratory ecological comparison cannot establish causation or individual risk.", "Scatter with linear fit"),
    Question("Did higher pupil–teacher ratios correspond to higher secondary dropout across jurisdictions?",
             "Quantify the staffing association and check whether the observed direction has statistical support.", "app_dropout.csv + app_ptr.csv", ALL,
             "Pair 2024–25 Secondary All PTR with Total secondary dropout by jurisdiction. Compute Spearman and descriptive OLS.",
             "Cross-sectional association. Aggregate ratios do not identify individual exposure or staffing effects.", "Scatter with linear fit"),
    Question("How consistent was the direction of the SC–ST secondary dropout gap across jurisdictions?",
             "Check whether the observed group difference generalises geographically.", "app_dropout.csv", ALL,
             "Pair 2024–25 Secondary SC and ST rates with gender Not specified. Calculate ST minus SC.",
             "Comparable OBC data are unavailable. The paired test is exploratory and jurisdiction-level.", "Paired comparison scatter"),
    Question("Which jurisdictions recorded the largest falls or rises in Government-school secondary dropout?",
             "Compare direction and change using direct Government-school data from a common source.", "app_dropout.csv · Lok Sabha Q2444", GOV,
             "Pair 2019–20 and 2020–21 Government secondary rates from Annexure III. Exclude boundary-affected jurisdictions.",
             "The Annexure labels 2018–19 UDISE, so it is excluded. Jammu and Kashmir, Ladakh and the merger-affected UT records are excluded. No causal claim.", "Diverging year-over-year bars"),
)

HEADLINE_YEAR = "2024-25"
GOV_YEARS = ["2019-20", "2020-21"]
BOUNDARY_AFFECTED = {"Jammu and Kashmir", "Ladakh", "Dadra and Nagar Haveli",
                     "Daman and Diu", "Dadra and Nagar Haveli and Daman and Diu"}


@dataclass
class Evidence:
    frame: pd.DataFrame
    figure: object
    period: str
    n: int
    observation: str
    answer: str
    interpretation: str
    source_ids: tuple


def scoped(frame, scope=ALL, gender="Total", social="All Categories"):
    return frame.loc[frame["management"].eq(scope) & frame["gender"].eq(gender)
                     & frame["social_category"].eq(social) & ~frame["pre_merger"]].dropna(subset=["value"])


def complete_years(frame, levels):
    required = set(levels)
    return tuple(year for year, rows in frame.groupby("year") if required.issubset(set(rows["level"])))


def inputs(number):
    if number == 1:
        return scoped(loaders.load_national_rates().query("indicator == 'dropout_rate'"))
    if number == 5:
        return scoped(loaders.load_retention())
    if number == 6:
        return scoped(loaders.load_transition())
    dropout = loaders.load_dropout()
    if number == 2:
        return scoped(dropout)
    if number == 4:
        return pd.concat([scoped(dropout, gender=group) for group in ("Boys", "Girls")],
                         ignore_index=True).query("level == 'Secondary'")
    if number == 9:
        return pd.concat([scoped(dropout, gender="Not specified", social=group) for group in ("SC", "ST")],
                         ignore_index=True).query("level == 'Secondary' and year == '2024-25'")
    if number == 10:
        return scoped(dropout, GOV, "Not specified", "Not specified").query("source_id == 'S7b35bdc262af'")
    return scoped(dropout).query("level == 'Secondary'")


def options(number):
    if number in {1, 7, 8, 9, 10}:
        return ()
    frame = inputs(number)
    levels = {2: STAGES, 5: [RETENTION[0], RETENTION[-1]], 6: TRANSITIONS}.get(number)
    return complete_years(frame, levels) if levels else tuple(sorted(frame["year"].unique()))


def default_year(number):
    years = options(number)
    return HEADLINE_YEAR if HEADLINE_YEAR in years else years[-1] if years else None


def reporting(frame):
    frame = frame.query("level == 'Secondary'").sort_values("year")
    comparable = frame[frame.year.ne("2025-26")]
    endpoint = []
    for series, rows in comparable.groupby("method_series"):
        first, last = rows.iloc[0], rows.iloc[-1]
        endpoint.append(f"{first.year} to {last.year}: {first.value:.1f}% to {last.value:.1f}% ({last.value-first.value:+.1f} pp)")
    fig = px.line(comparable, x="year", y="value", color="method_series", markers=True,
                  labels={"year": "Academic year", "value": "Dropout (%)", "method_series": "Reporting series"})
    latest = frame[frame.year.eq("2025-26")]
    if not latest.empty:
        fig.add_scatter(x=latest.year.tolist(), y=latest.value.tolist(), mode="markers",
                        marker={"symbol":"diamond-open", "size":12}, name="2025–26 coverage caveat")
        endpoint.append(f"2025–26 extract: {latest.value.iloc[0]:.1f}%")
    fig.update_xaxes(categoryorder="array", categoryarray=frame.year.tolist())
    return pack(frame, fig, f"{frame.year.min()} to {frame.year.max()}", len(frame), ". ".join(endpoint) + ".",
                "Secondary dropout fell between the comparable endpoints in both reporting series.",
                "The early student-wise series fell sharply and then rose before the end of the benchmark window.")


def pack(frame, figure, period, n, observation, answer, interpretation, sources=None):
    ids = tuple(sorted(frame.source_id.dropna().unique())) if sources is None else tuple(sorted(sources))
    figure.update_layout(margin=dict(l=12, r=12, t=35, b=18), height=420)
    figure.update_layout(colorway=PALETTE)
    return Evidence(frame, figure, period, n, observation, answer, interpretation, ids)


def rank(frame, year):
    ordered = frame.sort_values(["value", "state"]).copy()
    q1, q3 = ordered.value.quantile([.25,.75])
    iqr = q3-q1
    lower, upper = q1-1.5*iqr, q3+1.5*iqr
    ordered["tukey_flag"] = "Within fences"
    ordered.loc[ordered.value.lt(lower), "tukey_flag"] = "Low"
    ordered.loc[ordered.value.gt(upper), "tukey_flag"] = "High"
    low, high = ordered.iloc[0], ordered.iloc[-1]
    flagged = ordered[ordered.tukey_flag.ne("Within fences")]
    fig = px.scatter(ordered, y="state", x="value", color="tukey_flag", category_orders={"state":ordered.state.tolist()},
                     labels={"state":"State / UT", "value":"Secondary dropout (%)", "tukey_flag":"Tukey flag"})
    fig.add_vrect(x0=q1,x1=q3,fillcolor="#38bdf8",opacity=.15,line_width=0)
    for fence in (lower,upper):
        fig.add_vline(x=fence,line_dash="dot")
    ev = pack(ordered,fig,year,len(ordered),
              f"Median {ordered.value.median():.2f}%; IQR {iqr:.2f} pp ({q1:.2f}%–{q3:.2f}%). Tukey fences {lower:.2f}% and {upper:.2f}%.",
              "Flagged jurisdictions: " + ", ".join(f"{r.state} ({r.value:.1f}%, {r.tukey_flag.lower()})" for r in flagged.itertuples()) + "." if not flagged.empty else "No jurisdiction crossed either Tukey fence.",
              f"The extremes were {low.state} ({low.value:.1f}%) and {high.state} ({high.value:.1f}%). The shaded band is the middle half of jurisdictions.")
    ev.figure.update_layout(height=max(420,len(frame)*17))
    return ev


def stage_profile(frame, year, retention=False):
    stages = [RETENTION[0], RETENTION[-1]] if retention else STAGES
    pivot = frame[frame.level.isin(stages)].pivot(index="state", columns="level", values="value").reindex(columns=stages).dropna()
    pivot["gap"] = (pivot[stages[0]]-pivot[stages[-1]]) if retention else (pivot[stages[-1]]-pivot[stages[0]])
    pivot = pivot.sort_values("gap").reset_index()
    q1,q3 = pivot.gap.quantile([.25,.75])
    spread = f"Median gap {pivot.gap.median():.2f} pp; middle half {q1:.2f}–{q3:.2f} pp."
    if retention:
        fig = go.Figure()
        connectors = [[],[]]
        for row in pivot.itertuples(index=False, name=None):
            connectors[0].extend([row[1], row[2], None])
            connectors[1].extend([row[0], row[0], None])
        fig.add_scatter(x=connectors[0],y=connectors[1],mode="lines",line={"color":"#94a3b8","width":1},hoverinfo="skip",showlegend=False)
        for stage in stages:
            fig.add_scatter(x=pivot[stage],y=pivot.state,mode="markers",name=stage)
        fig.update_xaxes(title="Retention (%)")
        answer = f"Gaps ranged from {pivot.gap.min():.1f} pp in {pivot.iloc[0].state} to {pivot.gap.max():.1f} pp in {pivot.iloc[-1].state}."
    else:
        strict = pivot[stages[0]].lt(pivot[stages[1]]) & pivot[stages[1]].lt(pivot[stages[2]])
        pivot["strictly_increasing"] = strict
        fig = px.imshow(pivot[stages].to_numpy(), x=stages,y=pivot.state.tolist(),aspect="auto",
                        labels={"color":"Dropout (%)","x":"Education stage","y":"State / UT"})
        answer = f"Dropout strictly increased at both stage boundaries in {strict.sum()} of {len(pivot)} jurisdictions."
        exceptions = ", ".join(pivot.loc[~strict,"state"])
        spread += f" Exceptions (ties or reversals): {exceptions or 'none'}."
    ev = pack(pivot,fig,year,len(pivot),spread,answer,
              f"Computed from {len(pivot)} complete within-jurisdiction profiles.",
              frame.loc[frame.state.isin(pivot.state)&frame.level.isin(stages),"source_id"].dropna().unique())
    ev.figure.update_layout(height=max(440,len(pivot)*17))
    return ev


def government_change(frame):
    selected = frame[frame.level.eq("Secondary") & frame.year.isin(GOV_YEARS) & ~frame.state.isin(BOUNDARY_AFFECTED)]
    panel = selected.pivot(index="state",columns="year",values="value").reindex(columns=GOV_YEARS).dropna().reset_index()
    panel["change"] = (panel[GOV_YEARS[1]]-panel[GOV_YEARS[0]]).round(8)
    panel = panel.sort_values("change")
    lo,hi=panel.change.min(),panel.change.max()
    fell=", ".join(panel.loc[panel.change.eq(lo),"state"])
    rose=", ".join(panel.loc[panel.change.eq(hi),"state"])
    fig=px.bar(panel,x="change",y="state",orientation="h",hover_data=GOV_YEARS,
               labels={"change":"2020–21 minus 2019–20 (pp)","state":"State / UT"})
    fig.add_vline(x=0,line_dash="dot")
    ev=pack(panel,fig,"2019-20 to 2020-21",len(panel),
            f"{panel.change.lt(0).sum()} fell, {panel.change.gt(0).sum()} rose, {panel.change.eq(0).sum()} were unchanged; median {panel.change.median():+.2f} pp.",
            f"Largest fall: {fell} ({lo:+.1f} pp). Largest rise: {rose} ({hi:+.1f} pp).",
            "The comparison uses reported rates from one annexure and holds stage and management fixed.",selected.source_id.unique())
    ev.figure.update_layout(height=max(440,len(panel)*17))
    return ev


def paired(number, frame, year):
    group, a, b = {
        4: ("gender", "Boys", "Girls"), 9: ("social_category", "ST", "SC"),
    }[number]
    pivot = frame.pivot(index="state", columns=group, values="value").dropna(subset=[a,b]).reset_index()
    pivot["gap"] = pivot[a] - pivot[b]
    diff = pivot.gap
    greater, smaller, tied = int(diff.gt(0).sum()), int(diff.lt(0).sum()), int(diff.eq(0).sum())
    text = (f"{len(pivot)} paired jurisdictions. {a} was higher in {greater}, {b} was higher in {smaller}, "
            f"and {tied} tied. Median paired gap ({a} minus {b}) was {diff.median():+.2f} pp.")
    if number in {4, 9}:
        p = wilcoxon(diff, alternative="greater" if number == 9 else "two-sided").pvalue if diff.ne(0).any() else 1.0
        text += f" Paired Wilcoxon p = {p:.3g} ({'one-sided ST > SC' if number == 9 else 'two-sided'})."
    if number == 4:
        fig = px.bar(pivot.sort_values("gap"), y="state", x="gap", orientation="h",
                     hover_data=[a,b], labels={"state": "State / UT", "gap": "Boys minus girls (pp)"})
        fig.add_vline(x=0, line_dash="dot")
    elif number == 9:
        fig = px.scatter(pivot, x=b, y=a, hover_name="state", labels={b: "SC dropout (%)", a: "ST dropout (%)"})
        bounds = [float(pivot[[a,b]].min().min()), float(pivot[[a,b]].max().max())]
        fig.add_scatter(x=bounds, y=bounds, mode="lines", name="Equal rates", line={"dash":"dot"})
    answer = f"{a} had the higher reported rate in {greater} of {len(pivot)} matched jurisdictions."
    if number == 4:
        high, low = diff.max(), diff.min()
        boys_high = ", ".join(pivot.loc[diff.eq(high),"state"])
        girls_high = ", ".join(pivot.loc[diff.eq(low),"state"])
        answer += (f" Largest boys-minus-girls gap: {boys_high} ({high:+.1f} pp). "
                   f" Lowest: {girls_high} ({low:+.1f} pp).")
    if number == 9:
        text += f" IQR of paired gaps: {diff.quantile(.25):+.2f} to {diff.quantile(.75):+.2f} pp."
        answer += " The paired test " + ("indicates" if p < .05 else "does not establish") + " a higher ST rate at the 5% level."
    ids = frame.loc[frame.state.isin(pivot.state), "source_id"].dropna().unique()
    evidence = pack(pivot, fig, year, len(pivot), text, answer,
                    "This is a matched comparison among the jurisdictions shown.", ids)
    if number == 4:
        evidence.figure.update_layout(height=max(420, len(pivot)*17))
    return evidence


def transition(frame, year):
    frame = frame[frame.level.isin(TRANSITIONS)]
    panel = frame.pivot(index="state", columns="level", values="value").dropna(subset=TRANSITIONS)
    matched = frame[frame.state.isin(panel.index)]
    median = panel[TRANSITIONS].median()
    minima = panel.eq(panel.min(axis=1),axis=0).sum().sort_values(ascending=False)
    at_min = panel.eq(panel.min(axis=1),axis=0)
    tied = int(at_min.sum(axis=1).gt(1).sum())
    exceptions = ", ".join(panel.index[~at_min[minima.idxmax()]])
    text = ", ".join(f"{stage} {value:.2f}%" for stage, value in median.items())
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True,vertical_spacing=.11,
                      subplot_titles=("Progression rate by jurisdiction","Jurisdictions where this stage was lowest"))
    for trace in px.box(matched,x="level",y="value",color="level",points="all",hover_name="state").data:
        fig.add_trace(trace,row=1,col=1)
    fig.add_trace(go.Bar(x=TRANSITIONS,y=minima.reindex(TRANSITIONS),showlegend=False),row=2,col=1)
    fig.update_xaxes(categoryorder="array",categoryarray=TRANSITIONS)
    fig.update_yaxes(title="Rate (%)",row=1,col=1)
    fig.update_yaxes(title="Jurisdictions",row=2,col=1)
    return pack(matched, fig, year, len(panel), f"{len(panel)} complete jurisdictions; {tied} tied minima. Medians: {text}.",
                f"{minima.idxmax()} was lowest in {minima.max()} of {len(panel)} jurisdictions. Its median was {median[minima.idxmax()]:.2f}%.",
                f"Exceptions to the most common bottleneck: {exceptions or 'none'}. The same jurisdictions enter each stage comparison.")


def association(number, frame):
    year = "2020-21" if number == 7 else HEADLINE_YEAR
    frame = frame[frame.year.eq(year)].rename(columns={"value":"dropout"})
    ids = set(frame.source_id.dropna())
    if number == 7:
        mpi = mpi_headcounts(loaders.load_mpi())
        for label in mpi.mpi_source_ids:
            ids.update(label.split(" | "))
        context = mpi.rename(columns={"mpi_headcount_ratio":"context"})
        period, label = f"{year} dropout · NFHS-5 (2019–21)", "MPI headcount (%)"
    else:
        context = loaders.load_ptr().query("year == @year and level == 'Secondary' and management == 'All'")
        context = context[["state","value"]].rename(columns={"value":"context"})
        period, label = year, "Pupils per teacher"
        ids.add("Sea9792fb267e")  # Publisher table for the fixed 2024–25 Secondary PTR slice.
    frame = frame.merge(context, on="state", validate="one_to_one").dropna(subset=["context"])
    rho, p = spearmanr(frame.context, frame.dropout)
    fit = linregress(frame.context, frame.dropout)
    x = [frame.context.min(), frame.context.max()]
    fig = px.scatter(frame, x="context", y="dropout", hover_name="state",
                     labels={"context": label, "dropout": "Secondary dropout (%)"})
    fig.add_scatter(x=x, y=[fit.intercept+fit.slope*v for v in x], mode="lines", name="Descriptive OLS fit")
    answer = "The observed association was " + ("positive" if rho > 0 else "negative" if rho < 0 else "zero")
    answer += ". The rank test " + ("reached" if p < .05 else "did not reach") + " the 5% threshold."
    return pack(frame, fig, period, len(frame),
                f"{len(frame)} matched jurisdictions. Spearman ρ = {rho:.3f}, p = {p:.3g}. "
                f"OLS slope {fit.slope:+.3f} pp per unit; R² = {fit.rvalue**2:.3f}.",
                answer, "Read the scatter as a jurisdiction-level descriptive association.", ids)


def evidence(number, year=None):
    frame = inputs(number)
    years = options(number)
    if years:
        year = year or default_year(number)
        if year not in years:
            raise ValueError(f"No complete slice for Q{number}, {year}")
        frame = frame[frame.year.eq(year)]
    if number == 1:
        result = reporting(frame)
    elif number in {2,5}:
        result = stage_profile(frame, year, retention=number == 5)
    elif number == 10:
        result = government_change(frame)
    elif number == 3:
        result = rank(frame, year)
    elif number == 6:
        result = transition(frame, year)
    elif number in {7, 8}:
        result = association(number, frame)
    else:
        result = paired(number, frame, "2024-25" if number == 9 else year)
    result.figure.update_layout(title=QUESTIONS[number-1].title, title_font_size=15)
    return result
