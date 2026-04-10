"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics

Extract data from PostgreSQL, compute KPIs, run statistical tests,
and create visualizations for the executive summary.

Usage:
    python analysis.py
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine


def connect_db():
    """Create a SQLAlchemy engine connected to the amman_market database.

    Returns:
        engine: SQLAlchemy engine instance

    Notes:
        Use DATABASE_URL environment variable if set, otherwise default to:
        postgresql://postgres:postgres@localhost:5432/amman_market
    """
    # TODO: Create and return a SQLAlchemy engine using DATABASE_URL or a default
    database_url = os.getenv("DATABASE_URL",
                             "postgresql://postgres:postgres@localhost:5432/amman_market"
                            )
    
    engine = create_engine(database_url)
    return engine


def extract_data(engine):
    """Extract all required tables from the database into DataFrames.

    Args:
        engine: SQLAlchemy engine connected to amman_market

    Returns:
        dict: mapping of table names to DataFrames
              (e.g., {"customers": df, "products": df, "orders": df, "order_items": df})
    """
    # TODO: Query each table and return a dictionary of DataFrames
    customers = pd.read_sql("SELECT * FROM customers", engine)
    products = pd.read_sql("SELECT * FROM products", engine)
    orders = pd.read_sql("SELECT * FROM orders", engine)
    order_items = pd.read_sql("SELECT * FROM order_items", engine)

    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items
    }


def compute_kpis(data_dict):
    """Compute the 5 KPIs defined in kpi_framework.md.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of KPI names to their computed values (or DataFrames
              for time-series / cohort KPIs)

    Notes:
        At least 2 KPIs should be time-based and 1 should be cohort-based.
    """
    # TODO: Join tables as needed, then compute each KPI from your framework
    # TODO: Return results as a dictionary for use in visualizations
    
    customers = data_dict["customers"]
    products = data_dict["products"]
    orders = data_dict["orders"]
    order_items = data_dict["order_items"]

    # ---------------------------
    # Data Cleaning (required)
    # ---------------------------

    orders = orders[orders["status"] != "cancelled"]
    order_items = order_items[order_items["quantity"] <= 100]

    # ---------------------------
    # Join tables
    # ---------------------------
   
    df = (
        order_items
        .merge(orders, on="order_id")
        .merge(products, on="product_id")
        .merge(customers, on="customer_id")
    )

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]

    # -----------------------------
    # KPI 1 — Monthly Revenue (TIME)
    # -----------------------------

    df["month"] = df["order_date"].dt.to_period("M")
    monthly_revenue = df.groupby("month")["revenue"].sum().reset_index()

    # -----------------------------
    # KPI 2 — Weekly Orders (TIME)
    # -----------------------------

    df["week"] = df["order_date"].dt.to_period("W")
    weekly_orders = df.groupby("week")["order_id"].nunique().reset_index()

    # -----------------------------
    # KPI 3 — Revenue by City (COHORT)
    # -----------------------------

    revenue_by_city = (
        df.groupby("city")["revenue"]
        .sum()
        .reset_index()
        .sort_values("revenue", ascending=False)
    )
    
    # -----------------------------
    # KPI 4 — Average Order Value
    # -----------------------------
    order_values = df.groupby("order_id")["revenue"].sum()
    avg_order_value = order_values.mean()
    print(f"Average Order Value: ${avg_order_value:.2f}")
    # -----------------------------
    # KPI 5 — Revenue by Category
    # -----------------------------
    revenue_by_category = (
        df.groupby("category")["revenue"]
        .sum()
        .reset_index()
    )

    return {
        "monthly_revenue": monthly_revenue,
        "weekly_orders": weekly_orders,
        "revenue_by_city": revenue_by_city,
        "avg_order_value": avg_order_value,
        "revenue_by_category": revenue_by_category,
        "full_data": df,  # useful later for stats
    }


def run_statistical_tests(data_dict):
    """Run hypothesis tests to validate patterns in the data.

    Args:
        data_dict: dict of DataFrames from extract_data()

    Returns:
        dict: mapping of test names to results (test statistic, p-value,
              interpretation)

    Notes:
        Run at least one test. Consider:
        - Does average order value differ across product categories?
        - Is there a significant trend in monthly revenue?
        - Do customer cities differ in purchasing behavior?
    """
    # TODO: Select and run appropriate statistical tests
    # TODO: Interpret results (reject or fail to reject the null hypothesis)
    kpis = compute_kpis(data_dict)
    df = kpis["full_data"]

    results = {}

    # --------------------------------
    # TEST 1 — ANOVA (category effect)
    # --------------------------------
    order_values = (
        df.groupby(["order_id", "category"])["revenue"]
        .sum()
        .reset_index()
    )

    groups = [
        g["revenue"].values
        for _, g in order_values.groupby("category")
    ]

    f_stat, p_val = stats.f_oneway(*groups)

    results["anova_category_aov"] = {
        "test": "ANOVA",
        "statistic": f_stat,
        "p_value": p_val,
        "interpretation":
            "Significant differences exist between categories"
            if p_val < 0.05
            else "No significant difference between categories"
    }

    # --------------------------------
    # TEST 2 — T-test (top cities)
    # --------------------------------
    top_cities = (
        df.groupby("city")["revenue"]
        .sum()
        .nlargest(2)
        .index
    )

    city1, city2 = top_cities

    rev1 = df[df["city"] == city1]["revenue"]
    rev2 = df[df["city"] == city2]["revenue"]

    t_stat, p_val = stats.ttest_ind(rev1, rev2, equal_var=False)

    results["ttest_city_revenue"] = {
        "test": "Independent t-test",
        "statistic": t_stat,
        "p_value": p_val,
        "interpretation":
            "Cities differ significantly in revenue"
            if p_val < 0.05
            else "No significant revenue difference"
    }

    return results


def create_visualizations(kpi_results, stat_results):
    """Create publication-quality charts for all 5 KPIs.

    Args:
        kpi_results: dict from compute_kpis()
        stat_results: dict from run_statistical_tests()

    Returns:
        None

    Side effects:
        Saves at least 5 PNG files to the output/ directory.
        Each chart should have a descriptive title stating the finding,
        proper axis labels, and annotations where appropriate.
    """
    # TODO: Create one visualization per KPI, saved to output/
    # TODO: Use appropriate chart types (bar, line, scatter, heatmap, etc.)
    # TODO: Ensure titles state the insight, not just the data
    df = kpi_results["monthly_revenue"].copy()

    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df["month"] = df["month"].dt.to_timestamp()

    sns.set_palette("colorblind")

    # -------------------------
    # Monthly Revenue (line)
    # -------------------------
    plt.figure()
    sns.lineplot(
        data=df,
        x="month",
        y="revenue"
    )
    plt.title("Monthly Revenue Trend Shows Marketplace Growth")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/monthly_revenue.png")
    plt.close()

    # -------------------------
    # Weekly Orders
    # -------------------------

    df_weekly = kpi_results["weekly_orders"].copy()

    # FIX 1: Period → datetime
    df_weekly["week"] = df_weekly["week"].dt.to_timestamp()

    # FIX 2: ensure numeric
    df_weekly["order_id"] = pd.to_numeric(df_weekly["order_id"], errors="coerce")

    
    plt.figure()
    sns.lineplot(
        data=df_weekly,
        x="week",
        y="order_id"
    )
    plt.tight_layout()
    plt.title("Weekly Order Volume Trend")
    plt.xlabel("Week")
    plt.ylabel("Number of Orders")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("output/weekly_orders.png")
    plt.close()

    # -------------------------
    # Revenue by City
    # -------------------------
    plt.figure()
    
    city_df = kpi_results["revenue_by_city"].copy()
    city_df["revenue"] = pd.to_numeric(city_df["revenue"], errors="coerce")
    sns.barplot(
        data=city_df,
        x="city",
        y="revenue"
    )
    plt.title("Revenue Concentrated in Key Cities")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/revenue_by_city.png")
    plt.close()

    # -------------------------
    # Category Distribution (boxplot)
    # -------------------------
    plt.figure()
    sns.boxplot(
        x="category",
        y="revenue",
        data=kpi_results["full_data"]
    )
    plt.title("Order Value Distribution Differs by Category")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("output/category_boxplot.png")
    plt.close()

    # -------------------------
    # Heatmap (city × category)
    # -------------------------
    pivot = kpi_results["full_data"].pivot_table(
        values="revenue",
        index="city",
        columns="category",
        aggfunc="sum"
    )

    plt.figure()
    sns.heatmap(pivot, cmap="viridis")
    plt.title("Revenue Heatmap by City and Category")
    plt.tight_layout()
    plt.savefig("output/heatmap.png")
    plt.close()


def main():
    """Orchestrate the full analysis pipeline."""
    os.makedirs("output", exist_ok=True)

    # TODO: Connect to the database
    # TODO: Extract data
    # TODO: Compute KPIs
    # TODO: Run statistical tests
    # TODO: Create visualizations
    # TODO: Print a summary of KPI values and test results

    engine = connect_db()
    data = extract_data(engine)

    kpis = compute_kpis(data)
    stats_results = run_statistical_tests(data)

    create_visualizations(kpis, stats_results)

    print("\n=== KPI SUMMARY ===")
    print(f"Average Order Value: ${kpis['avg_order_value']:.2f}")

    print("\n=== STAT TESTS ===")
    for name, res in stats_results.items():
        print(name, res)
    
    print("Analysis completed. Charts saved in output/")


if __name__ == "__main__":
    main()
