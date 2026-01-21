import pandas as pd
import os

# Charger les données (utilisez le bon chemin selon vos fichiers)
customers = pd.read_csv("data/processed/cleaned_customers.csv")
orders = pd.read_csv("data/processed/cleaned_orders.csv")
order_details = pd.read_csv("data/processed/cleaned_order_details.csv")
products = pd.read_csv("data/processed/cleaned_products.csv")

print("🔗 Jointure 1/3 : customers + orders")
# Jointure 1: customers ↔ orders
step1 = pd.merge(orders, customers, on="customerid", how="left")
print(f"   Résultat : {len(step1):,} lignes")

print("🔗 Jointure 2/3 : + order_details")
# Jointure 2: ajouter order_details
step2 = pd.merge(order_details, step1, on="orderid", how="left")
print(f"   Résultat : {len(step2):,} lignes")

print("🔗 Jointure 3/3 : + products")
# Jointure 3: ajouter products
final_data = pd.merge(step2, products, on="productid", how="left")
print(f"   Résultat final : {len(final_data):,} lignes")

# Calculer le total
if all(col in final_data.columns for col in ['quantity', 'unit_price', 'discount']):
    final_data['total'] = final_data['quantity'] * final_data['unit_price'] * (1 - final_data['discount'].fillna(0))

# Sauvegarder
final_data.to_csv("data/final/merged_dataset.csv", index=False)
print(f"\n✅ Dataset sauvegardé : data/final/merged_dataset.csv")
print(f"   Colonnes : {len(final_data.columns)}")
print(f"   Lignes : {len(final_data):,}")