import pandas as pd

# Charger
df = pd.read_csv(r"data/final\merged_dataset.csv")

print("=" * 60)
print("🔍 VÉRIFICATION RAPIDE DES COLONNES")
print("=" * 60)

print(f"\n📊 Dimensions : {df.shape[0]} lignes × {df.shape[1]} colonnes")

print(f"\n📋 LISTE DES COLONNES :")
for i, col in enumerate(df.columns, 1):
    dtype = df[col].dtype
    non_nulls = df[col].count()
    percentage = (non_nulls / len(df)) * 100
    
    # Afficher avec code couleur
    if 'unit' in col.lower() and 'price' in col.lower():
        print(f"💰 {i:2}. {col:<25} [{dtype}] - {non_nulls:,} non-nulls ({percentage:.1f}%)")
    elif 'quantity' in col.lower() or 'qty' in col.lower():
        print(f"📦 {i:2}. {col:<25} [{dtype}] - {non_nulls:,} non-nulls ({percentage:.1f}%)")
    elif 'discount' in col.lower():
        print(f"🎯 {i:2}. {col:<25} [{dtype}] - {non_nulls:,} non-nulls ({percentage:.1f}%)")
    elif col.endswith('_x') or col.endswith('_y'):
        print(f"⚠️  {i:2}. {col:<25} [{dtype}] - {non_nulls:,} non-nulls ({percentage:.1f}%)")
    else:
        print(f"   {i:2}. {col:<25} [{dtype}] - {non_nulls:,} non-nulls ({percentage:.1f}%)")

# Vérifier les colonnes essentielles
print(f"\n🎯 COLONNES ESSENTIELLES POUR line_total :")
essentials = ['unitprice', 'quantity', 'discount']
for col in essentials:
    if col in df.columns:
        print(f"✅ {col} : PRÉSENT ({df[col].dtype})")
    else:
        # Chercher des alternatives
        alts = [c for c in df.columns if col in c.lower()]
        if alts:
            print(f"🔍 {col} : ABSENT → Alternatives : {alts}")
        else:
            print(f"❌ {col} : ABSENT")