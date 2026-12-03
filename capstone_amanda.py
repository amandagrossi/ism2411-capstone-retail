"""
ISM2411 Capstone — Retail Store Sales
Author: Amanda Grossi Ferreira

Business questions:
1. Which product category drove the most net revenue, and how large was its share?
2. Which region led net revenue, and how far ahead was it?
3. How did Corporate customers differ from Consumers in total revenue and average revenue per order line?
4. What seasonal pattern appeared, and which month was strongest?
5. Which category created the largest return loss, and how concentrated was it?

AI disclosure: Codex was used for project setup, Python and pandas syntax,
debugging, question development, chart formatting, interpretation checks, and
documentation support. Amanda reviewed the dataset, questions, results, and
submission materials.
"""

import os
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_DIR / ".matplotlib"))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter


RAW_DATA_FILE = PROJECT_DIR / "data" / "capstone_retail.csv"
CLEAN_DATA_FILE = PROJECT_DIR / "data" / "clean_data.csv"
CHARTS_DIR = PROJECT_DIR / "charts"
RESULTS_DIR = PROJECT_DIR / "results"


def load_and_clean_data(file_path: Path) -> tuple[pd.DataFrame, dict]:
    """Load the raw data and apply documented cleaning decisions."""
    df = pd.read_csv(file_path)
    raw_rows = len(df)

    df.columns = (
        df.columns.str.strip().str.lower().str.replace(" ", "_", regex=False)
    )

    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    df["order_date"] = pd.to_datetime(
        df["order_date"], format="mixed", errors="coerce"
    )
    invalid_date_count = int(df["order_date"].isna().sum())
    df = df.dropna(subset=["order_date"]).copy()

    df["unit_price"] = pd.to_numeric(
        df["unit_price"]
        .astype("string")
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip(),
        errors="coerce",
    )
    invalid_price_count = int(df["unit_price"].isna().sum())
    df = df.dropna(subset=["unit_price"]).copy()

    df["product_category"] = (
        df["product_category"].astype("string").str.strip().str.title()
    )
    df["product_category"] = df["product_category"].replace(
        {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
    )

    missing_region_count = int(df["region"].isna().sum())
    df["region"] = df["region"].fillna("Unknown")

    invalid_quantity_mask = (df["quantity_sold"] <= 0) | (
        df["quantity_sold"] == 9999
    )
    invalid_quantity_count = int(invalid_quantity_mask.sum())
    df.loc[invalid_quantity_mask, "quantity_sold"] = pd.NA
    missing_quantity_count = int(df["quantity_sold"].isna().sum())
    quantity_fill_value = int(df["quantity_sold"].median())
    df["quantity_sold"] = (
        df["quantity_sold"].fillna(quantity_fill_value).astype("Int64")
    )

    # Negative unit prices are valid returns, so they remain in the analysis.
    df["revenue"] = df["unit_price"] * df["quantity_sold"]

    cleaning_log = {
        "raw_rows": raw_rows,
        "duplicates_removed": duplicate_count,
        "invalid_dates_removed": invalid_date_count,
        "invalid_prices_removed": invalid_price_count,
        "missing_regions_labeled_unknown": missing_region_count,
        "invalid_quantities_replaced": invalid_quantity_count,
        "missing_or_invalid_quantities_filled": missing_quantity_count,
        "quantity_median_used": quantity_fill_value,
        "clean_rows": len(df),
    }
    return df, cleaning_log


def currency(value: float) -> str:
    """Format a number as U.S. currency."""
    return f"${value:,.2f}"


def compact_currency(value: float) -> str:
    """Format chart labels without hiding smaller return values."""
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.1f}M"
    if abs(value) >= 10_000:
        return f"${value / 1_000:,.0f}K"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.0f}"


def analyze_data(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create the summary tables used to answer the business questions."""
    category = (
        df.groupby("product_category", as_index=False)
        .agg(
            orders=("revenue", "size"),
            units_sold=("quantity_sold", "sum"),
            net_revenue=("revenue", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
    )

    region = (
        df.groupby("region", as_index=False)
        .agg(
            orders=("revenue", "size"),
            units_sold=("quantity_sold", "sum"),
            net_revenue=("revenue", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
    )

    segment = (
        df.groupby("customer_segment", as_index=False)
        .agg(
            orders=("revenue", "size"),
            units_sold=("quantity_sold", "sum"),
            net_revenue=("revenue", "sum"),
            average_order_revenue=("revenue", "mean"),
        )
        .sort_values("net_revenue", ascending=False)
    )

    monthly = (
        df.assign(month=df["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)
        .agg(
            orders=("revenue", "size"),
            units_sold=("quantity_sold", "sum"),
            net_revenue=("revenue", "sum"),
        )
    )

    returns = (
        df.loc[df["revenue"] < 0]
        .groupby("product_category", as_index=False)
        .agg(
            return_rows=("revenue", "size"),
            return_value=("revenue", "sum"),
        )
    )
    returns["return_cost"] = -returns["return_value"]
    returns = returns.sort_values("return_cost", ascending=False)

    for table in (category, region, segment, monthly, returns):
        currency_columns = [
            column
            for column in table.columns
            if column in {
                "net_revenue",
                "average_order_revenue",
                "return_value",
                "return_cost",
            }
        ]
        table[currency_columns] = table[currency_columns].round(2)

    return {
        "category_summary": category,
        "region_summary": region,
        "segment_summary": segment,
        "monthly_summary": monthly,
        "returns_summary": returns,
    }


def save_summary_tables(tables: dict[str, pd.DataFrame]) -> None:
    """Export each analysis table as a CSV file."""
    RESULTS_DIR.mkdir(exist_ok=True)
    for name, table in tables.items():
        table.to_csv(RESULTS_DIR / f"{name}.csv", index=False)


def style_axis(ax: plt.Axes, title: str, xlabel: str = "", ylabel: str = "") -> None:
    """Apply one consistent visual style to every chart."""
    ax.set_title(title, fontsize=15, weight="bold", pad=14)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def add_currency_labels(ax: plt.Axes, horizontal: bool = False) -> None:
    """Add readable currency labels to bars."""
    for container in ax.containers:
        labels = [compact_currency(bar.get_width()) for bar in container]
        if not horizontal:
            labels = [compact_currency(bar.get_height()) for bar in container]
        ax.bar_label(container, labels=labels, padding=3, fontsize=9)


def create_charts(tables: dict[str, pd.DataFrame]) -> None:
    """Create one chart for each capstone business question."""
    CHARTS_DIR.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    category = tables["category_summary"].sort_values("net_revenue")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=category,
        x="net_revenue",
        y="product_category",
        hue="product_category",
        palette="Blues_d",
        legend=False,
        ax=ax,
    )
    style_axis(ax, "Net Revenue by Product Category", "Net revenue", "")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_currency(value)))
    add_currency_labels(ax, horizontal=True)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_revenue_by_category.png", dpi=200)
    plt.close(fig)

    region = tables["region_summary"]
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(
        data=region,
        x="region",
        y="net_revenue",
        hue="region",
        palette="crest",
        legend=False,
        ax=ax,
    )
    style_axis(ax, "Net Revenue by Region", "", "Net revenue")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_currency(value)))
    add_currency_labels(ax)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_revenue_by_region.png", dpi=200)
    plt.close(fig)

    segment = tables["segment_summary"]
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(
        data=segment,
        x="customer_segment",
        y="net_revenue",
        hue="customer_segment",
        palette="flare",
        legend=False,
        ax=ax,
    )
    style_axis(ax, "Net Revenue by Customer Segment", "", "Net revenue")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_currency(value)))
    add_currency_labels(ax)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_revenue_by_segment.png", dpi=200)
    plt.close(fig)

    monthly = tables["monthly_summary"]
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.lineplot(
        data=monthly,
        x="month",
        y="net_revenue",
        marker="o",
        linewidth=2.5,
        color="#1f6f8b",
        ax=ax,
    )
    ax.tick_params(axis="x", rotation=45)
    style_axis(ax, "Monthly Net Revenue in 2025", "Month", "Net revenue")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_currency(value)))
    peak = monthly.loc[monthly["net_revenue"].idxmax()]
    ax.annotate(
        f"Peak: {peak['month']}\n{currency(peak['net_revenue'])}",
        xy=(peak["month"], peak["net_revenue"]),
        xytext=(-100, 25),
        textcoords="offset points",
        arrowprops={"arrowstyle": "->", "color": "#333333"},
        fontsize=10,
    )
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_monthly_revenue.png", dpi=200)
    plt.close(fig)

    returns = tables["returns_summary"].sort_values("return_cost")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=returns,
        x="return_cost",
        y="product_category",
        hue="product_category",
        palette="Reds_d",
        legend=False,
        ax=ax,
    )
    style_axis(ax, "Value of Returns by Product Category", "Return value", "")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: compact_currency(value)))
    add_currency_labels(ax, horizontal=True)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_returns_by_category.png", dpi=200)
    plt.close(fig)


def print_answers(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
    """Print concise answers to the five business questions."""
    category = tables["category_summary"].iloc[0]
    region = tables["region_summary"].iloc[0]
    segment = tables["segment_summary"].iloc[0]
    monthly = tables["monthly_summary"]
    peak_month = monthly.loc[monthly["net_revenue"].idxmax()]
    returns = tables["returns_summary"].iloc[0]

    total_net_revenue = df["revenue"].sum()
    gross_sales = df.loc[df["revenue"] > 0, "revenue"].sum()
    total_return_cost = -df.loc[df["revenue"] < 0, "revenue"].sum()
    category_share = category["net_revenue"] / total_net_revenue
    second_region = tables["region_summary"].iloc[1]
    region_lead = region["net_revenue"] - second_region["net_revenue"]
    consumer = tables["segment_summary"].loc[
        tables["segment_summary"]["customer_segment"] == "Consumer"
    ].iloc[0]
    fourth_quarter_revenue = monthly.loc[
        monthly["month"].isin(["2025-10", "2025-11", "2025-12"]),
        "net_revenue",
    ].sum()
    return_share = returns["return_cost"] / total_return_cost

    print("\n" + "=" * 72)
    print("ISM2411 CAPSTONE: RETAIL STORE SALES ANALYSIS")
    print("=" * 72)
    print(
        f"Analysis period: {df['order_date'].min():%B %d, %Y} to "
        f"{df['order_date'].max():%B %d, %Y}"
    )
    print(f"Clean order rows: {len(df):,}")
    print(f"Gross sales: {currency(gross_sales)}")
    print(f"Returns: {currency(total_return_cost)}")
    print(f"Net revenue: {currency(total_net_revenue)}")

    print("\n1. Which product category drove the most net revenue, and how large was its share?")
    print(
        f"   {category['product_category']} at {currency(category['net_revenue'])}, "
        f"or {category_share:.1%} of total net revenue."
    )

    print("\n2. Which region led net revenue, and how far ahead was it?")
    print(
        f"   {region['region']} at {currency(region['net_revenue'])}, leading "
        f"{second_region['region']} by {currency(region_lead)}."
    )

    print(
        "\n3. How did Corporate customers differ from Consumers in revenue "
        "and average revenue per order line?"
    )
    print(
        f"   Corporate generated {currency(segment['net_revenue'])} and averaged "
        f"{currency(segment['average_order_revenue'])} per order line; Consumer generated "
        f"{currency(consumer['net_revenue'])} and averaged "
        f"{currency(consumer['average_order_revenue'])} per order line."
    )

    print("\n4. What seasonal pattern appeared, and which month was strongest?")
    print(
        f"   {peak_month['month']} led at {currency(peak_month['net_revenue'])}; "
        f"Q4 generated {currency(fourth_quarter_revenue)}, or "
        f"{fourth_quarter_revenue / total_net_revenue:.1%} of annual net revenue."
    )

    print("\n5. Which category created the largest return loss, and how concentrated was it?")
    print(
        f"   {returns['product_category']} at "
        f"{currency(returns['return_cost'])} across "
        f"{int(returns['return_rows'])} return rows, or {return_share:.1%} of all "
        "return value."
    )
    print("\nCharts saved in:", CHARTS_DIR)
    print("Summary tables saved in:", RESULTS_DIR)


def main() -> None:
    """Run the complete capstone workflow."""
    df, cleaning_log = load_and_clean_data(RAW_DATA_FILE)
    CLEAN_DATA_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(CLEAN_DATA_FILE, index=False)

    tables = analyze_data(df)
    save_summary_tables(tables)
    create_charts(tables)

    print("DATA CLEANING SUMMARY")
    for item, value in cleaning_log.items():
        print(f"{item.replace('_', ' ').title()}: {value:,}")
    print_answers(df, tables)


if __name__ == "__main__":
    main()
