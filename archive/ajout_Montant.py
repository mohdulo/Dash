import pandas as pd

# 1. Charger
df = pd.read_csv(r"data/final\merged_dataset.csv")

# 2. Afficher TOUTES les colonnes pour comprendre
print("🎯 VOTRE DATASET ACTUEL :")
print("Colonnes :", list(df.columns))

# 3. SOLUTION : Garder unit_price_x, supprimer unit_price_y
if 'unitprice_x' in df.columns:
    # Renommer unit_price_x en unit_price
    df.rename(columns={'unitprice_x': 'unitprice'}, inplace=True)
    print("✓ unitprice_x renommé en unitprice")
    
if 'unitprice_y' in df.columns:
    # Supprimer unit_price_y (prix catalogue, pas nécessaire pour les ventes)
    df.drop(columns=['unitprice_y'], inplace=True)
    print("✓ unitprice_y supprimé")

# 4. Faire la même chose pour d'autres colonnes en double
# Chercher toutes les colonnes avec _x ou _y
for col in df.columns:
    if col.endswith('_x'):
        new_name = col.replace('_x', '')
        df.rename(columns={col: new_name}, inplace=True)
        print(f"✓ {col} → {new_name}")
    elif col.endswith('_y'):
        df.drop(columns=[col], inplace=True)
        print(f"✓ {col} supprimé")

# 5. Maintenant calculer line_total
print("\n🧮 Calcul de line_total...")
df['line_total'] = df['unitprice'] * df['quantity'] * (1 - df['discount'].fillna(0))
df['line_total'] = df['line_total'].round(2)

# 6. Sauvegarder
df.to_csv(r"data/final\merged_dataset.csv", index=False)

print(f"\n✅ TERMINÉ !")
print(f"   Lignes : {len(df):,}")
print(f"   Colonnes : {len(df.columns)}")
print(f"   Montant total : {df['line_total'].sum():,.2f}")