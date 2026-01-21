from __future__ import annotations

from pathlib import Path
import pandas as pd


def _read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    return df


def main() -> None:
    raw_dir = Path("data/raw")
    out_dir = Path("data/processed")
    out_dir.mkdir(parents=True, exist_ok=True)

    orders = _read_csv(raw_dir / "orders.csv")
    details = _read_csv(raw_dir / "order_details.csv")
    products = _read_csv(raw_dir / "products.csv")
    customers = _read_csv(raw_dir / "customers.csv")

    # Bonus (catégorie) si présent
    categories_path = raw_dir / "categories.csv"
    categories = _read_csv(categories_path) if categories_path.exists() else None

    # Parse dates (adapter si besoin)
    for col in ["OrderDate", "ShippedDate", "RequiredDate"]:
        if col in orders.columns:
            orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # --- Construire fact_sales ---
    # Join orders + order_details
    fact = details.merge(
        orders[["OrderID", "CustomerID", "OrderDate", "ShippedDate", "RequiredDate"]],
        on="OrderID",
        how="left",
        validate="many_to_one",
    )

    # Join products (pour nom produit / catégorie)
    prod_cols = [c for c in ["ProductID", "ProductName", "CategoryID"] if c in products.columns]
    fact = fact.merge(
        products[prod_cols],
        on="ProductID",
        how="left",
        validate="many_to_one",
    )

    # Join customers (pays, ville…)
    cust_cols = [c for c in ["CustomerID", "CompanyName", "Country", "City"] if c in customers.columns]
    fact = fact.merge(
        customers[cust_cols],
        on="CustomerID",
        how="left",
        validate="many_to_one",
    )

    # Join categories (si dispo)
    if categories is not None and "CategoryID" in fact.columns and "CategoryID" in categories.columns:
        cat_cols = [c for c in ["CategoryID", "CategoryName"] if c in categories.columns]
        fact = fact.merge(categories[cat_cols], on="CategoryID", how="left", validate="many_to_one")
    else:
        if "CategoryName" not in fact.columns:
            fact["CategoryName"] = pd.NA

    # Typage et métriques
    for col in ["UnitPrice", "Quantity", "Discount"]:
        if col in fact.columns:
            fact[col] = pd.to_numeric(fact[col], errors="coerce")

    fact["Discount"] = fact["Discount"].fillna(0.0)
    fact["UnitPrice"] = fact["UnitPrice"].fillna(0.0)
    fact["Quantity"] = fact["Quantity"].fillna(0.0)

    # CA en tenant compte de la remise (attention KPI #1)
    fact["Revenue"] = fact["UnitPrice"] * fact["Quantity"] * (1.0 - fact["Discount"])

    # Mois (pour tendances)
    if "OrderDate" in fact.columns:
        fact["OrderMonth"] = fact["OrderDate"].dt.to_period("M").dt.to_timestamp()
    else:
        fact["OrderMonth"] = pd.NaT

    # Sauvegarde
    fact_path = out_dir / "fact_sales.parquet"
    fact.to_parquet(fact_path, index=False)

    # (Optionnel) dims
    customers.to_parquet(out_dir / "dim_customers.parquet", index=False)
    products.to_parquet(out_dir / "dim_products.parquet", index=False)
    if categories is not None:
        categories.to_parquet(out_dir / "dim_categories.parquet", index=False)

    print(f"OK: {fact_path} ({len(fact):,} lignes)")


if __name__ == "__main__":
    main()