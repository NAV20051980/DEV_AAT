"""The ten faculty-required questions and their reproducible evidence."""

from dataclasses import dataclass

import pandas as pd
import plotly.express as px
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
    Question("How did national secondary dropout change within each reporting period?",
             "Describe changes before and after the reporting break.", "app_national_rates.csv", ALL,
             "Select national Secondary dropout, Total gender and All Categories. Split by reporting series.",
             "The 2022–23 methods are different. The lines cannot estimate change across the break.", "Segmented line"),
    Question("Which standard stage had the highest national dropout rate in a common reporting year?",
             "Compare three stage rates within the same year.", "app_national_rates.csv", ALL,
             "Keep national Total and All Categories with all three standard stages present.",
             "Stage rates describe different education cohorts. 2025–26 source coverage varies.", "Ordered bars"),
    Question("How widely did secondary dropout rates vary between reporting states and UTs?",
             "Identify the spread and endpoints among reporting jurisdictions.", "app_dropout.csv", ALL,
             "Keep Secondary, Total, All Categories and exclude the flagged pre-merger UTs. Rank observed rates.",
             "The ranking can change as coverage changes. It is neither a school ranking nor population-weighted.", "Horizontal ranked bars"),
    Question("How did secondary dropout differ between boys and girls across matched jurisdictions?",
             "Compare within-jurisdiction gender differences.", "app_dropout.csv", ALL,
             "Pivot Boys and Girls by jurisdiction and keep complete same-year, All Categories pairs.",
             "Matched jurisdictions are weighted equally. The test is exploratory and jurisdiction-level.", "Diverging horizontal bars"),
    Question("At which reported stage was national retention lowest?",
             "Compare the reported national cumulative retention rates.", "app_national_retention.csv", ALL,
             "Keep the four named retention stages and require a complete national Total and All Categories slice.",
             "These are published cumulative stage rates. The difference is not the observed loss of one tracked cohort.", "Ordered bars"),
    Question("Which transition had the lowest median progression rate across comparable jurisdictions?",
             "Locate the lowest median among the three standard transitions.", "app_transition.csv", ALL,
             "Use Total and All Categories. Keep the same complete reporting jurisdictions across the three transitions.",
             "Medians are unweighted. Progression rates cannot be interpreted as complements of dropout.", "Grouped box plots"),
    Question("How was multidimensional poverty associated with state-level secondary dropout?",
             "Measure the association of NFHS-5 headcount with secondary dropout.", "app_dropout.csv + app_mpi.csv", ALL,
             "Match 2020–21 Total secondary dropout to one NFHS-5 overall headcount per jurisdiction. Use Spearman and descriptive OLS.",
             "Ecological observational comparison. Neither correlation nor the fitted line establishes causation.", "Scatter with linear fit"),
    Question("How was pupil–teacher ratio associated with secondary dropout in the latest matched year?",
             "Measure the association between staffing ratios and secondary dropout.", "app_dropout.csv + app_ptr.csv", ALL,
             "Match 2025–26 Secondary All PTR and Total secondary dropout by jurisdiction. Use Spearman and descriptive OLS.",
             "Coverage varies in 2025–26. The association cannot quantify the effect of hiring teachers.", "Scatter with linear fit"),
    Question("How did secondary dropout differ between SC and ST in jurisdictions reporting both?",
             "Compare paired SC and ST rates within jurisdictions.", "app_dropout.csv", ALL,
             "Use 2024–25 Secondary rows with gender Not specified. Pair SC and ST within jurisdiction.",
             "A directly comparable OBC series is unavailable. The comparison is descriptive at jurisdiction level.", "Paired comparison scatter"),
    Question("How did Government-school primary and secondary dropout differ in the Lok Sabha Q2444 series?",
             "Make a direct Government-school comparison within one publication.", "app_dropout.csv · Lok Sabha Q2444", GOV,
             "Use only Q2444 and its source labels Not specified for gender and social group. Pair Primary and Secondary by jurisdiction.",
             "Gender and social groups are unspecified. The source does not establish a matched Government-versus-all-school comparison.", "Grouped paired bars"),
)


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
    if number in {1, 2}:
        return scoped(loaders.load_national_rates().query("indicator == 'dropout_rate'"))
    if number == 5:
        return scoped(loaders.load_national_retention())
    if number == 6:
        return scoped(loaders.load_transition())
    dropout = loaders.load_dropout()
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
    if number in {1, 7, 8, 9}:
        return ()
    frame = inputs(number)
    levels = {2: STAGES, 5: RETENTION, 6: TRANSITIONS, 10: ["Primary", "Secondary"]}.get(number)
    return complete_years(frame, levels) if levels else tuple(sorted(frame["year"].unique()))


def reporting(number, frame, year):
    if number == 1:
        frame = frame.query("level == 'Secondary'").sort_values("year")
        endpoint = []
        for series, rows in frame.groupby("method_series"):
            a, b = rows.iloc[0], rows.iloc[-1]
            endpoint.append(f"{series.replace('_', ' ')} {a.year}–{b.year}: {a.value:.1f}% to {b.value:.1f}% ({b.value-a.value:+.1f} pp)")
        fig = px.line(frame, x="year", y="value", color="method_series", markers=True,
                      labels={"year": "Academic year", "value": "Dropout (%)", "method_series": "Reporting series"})
        text = "; ".join(endpoint) + "."
        return pack(frame, fig, f"{frame.year.min()} to {frame.year.max()}", len(frame), text,
                    "Secondary dropout fell between the first and last available observations in each reporting period." if all(
                        g.value.iloc[-1] < g.value.iloc[0] for _, g in frame.groupby("method_series")
                    ) else "The period-to-period endpoint changes are shown above.",
                    "Read slopes and endpoints within each reporting segment.")
    stages = STAGES if number == 2 else RETENTION
    frame = frame[frame.level.isin(stages)].set_index("level").loc[stages].reset_index()
    rate = "Dropout" if number == 2 else "Retention"
    fig = px.bar(frame, x="level", y="value", color="level", text_auto=".1f",
                 labels={"level": "Education stage", "value": f"{rate} (%)"})
    row = frame.loc[frame.value.idxmax() if number == 2 else frame.value.idxmin()]
    values = ", ".join(f"{r.level} {r.value:.1f}%" for r in frame.itertuples())
    return pack(frame, fig, year, len(frame), values + ".",
                f"{row.level} recorded the {'highest' if number == 2 else 'lowest'} rate at {row.value:.1f}%.",
                "Compare the published stage rates for the selected year.")


def pack(frame, figure, period, n, observation, answer, interpretation, sources=None):
    ids = tuple(sorted(frame.source_id.dropna().unique())) if sources is None else tuple(sorted(sources))
    figure.update_layout(margin=dict(l=12, r=12, t=35, b=18), height=420)
    figure.update_layout(colorway=PALETTE)
    return Evidence(frame, figure, period, n, observation, answer, interpretation, ids)


def rank(frame, year):
    ordered = frame.sort_values(["value", "state"])
    low, high = ordered.iloc[0], ordered.iloc[-1]
    spread = high.value - low.value
    fig = px.bar(ordered, y="state", x="value", orientation="h",
                 labels={"state": "State / UT", "value": "Secondary dropout (%)"})
    ev = pack(ordered, fig, year, len(ordered),
              f"{len(ordered)} jurisdictions reported rates. The median was {ordered.value.median():.1f}%.",
              f"Rates spanned {spread:.1f} pp, from {low.state} ({low.value:.1f}%) to {high.state} ({high.value:.1f}%).",
              "This is the observed range among the jurisdictions with available data.")
    ev.figure.update_layout(height=max(420, len(frame)*17))
    return ev


def paired(number, frame, year):
    group, a, b = {
        4: ("gender", "Boys", "Girls"), 9: ("social_category", "ST", "SC"),
        10: ("level", "Secondary", "Primary"),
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
    else:
        fig = px.bar(pivot, x="state", y=[a,b], barmode="group",
                     labels={"state": "State / UT", "value": "Government dropout (%)", "variable": "Stage"})
    answer = f"{a} had the higher reported rate in {greater} of {len(pivot)} matched jurisdictions."
    if number == 9:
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
    fig = px.box(matched, x="level", y="value", color="level", points="all",
                 category_orders={"level": TRANSITIONS}, hover_name="state",
                 labels={"level": "Transition", "value": "Progression rate (%)"})
    text = ", ".join(f"{stage} {value:.2f}%" for stage, value in median.items())
    return pack(matched, fig, year, len(panel), f"{len(panel)} jurisdictions with all three rates. Medians: {text}.",
                f"{median.idxmin()} had the lowest median, {median.min():.2f}%.",
                "The boxes summarise the distribution across the same jurisdictions for each transition.")


def association(number, frame):
    year = "2020-21" if number == 7 else "2025-26"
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
        ids.add("S40aff9805aae")  # UDISE+ 2025–26 Secondary PTR table in the source registry.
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
        year = year or years[-1]
        if year not in years:
            raise ValueError(f"No complete slice for Q{number}, {year}")
        frame = frame[frame.year.eq(year)]
    if number in {1, 2, 5}:
        result = reporting(number, frame, year)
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
