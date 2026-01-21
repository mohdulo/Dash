import pandas as pd
import os

print("=" * 60)
print("⚡ TEST RAPIDE DU DATASET")
print("=" * 60)

# Trouver le fichier le plus récent
files = []
for file in os.listdir("data/final"):
    if 'merged' in file.lower() or 'sales' in file.lower():
        files.append((os.path.getmtime(f"data/final/{file}"), file))

if not files:
    print("❌ Aucun fichier trouvé dans data/final/")
    exit()

# Prendre le plus récent
latest_file = max(files)[1]
file_path = f"data/final/{latest_file}"

print(f"\n📁 Fichier : {latest_file}")

# Charger
if file_path.endswith('.parquet'):
    df = pd.read_parquet(file_path)
else:
    df = pd.read_csv(file_path)

print(f"✅ Chargé : {len(df):,} lignes, {len(df.columns)} colonnes")

# Aperçu rapide
print(f"\n🔍 APERÇU DES COLONNES :")
for col in df.columns[:15]:
    print(f"  • {col}")

if len(df.columns) > 15:
    print(f"  ... et {len(df.columns) - 15} autres")

# Vérifier les colonnes essentielles
essential = ['order_id', 'customer_id', 'product_id', 'quantity', 'unit_price']
print(f"\n🎯 COLONNES ESSENTIELLES :")
for col in essential:
    if col in df.columns:
        print(f"  ✅ {col}")
    else:
        print(f"  ❌ {col} (manquante)")

# Test simple de jointure
print(f"\n🧪 TEST DE JOINTURE :")
if all(col in df.columns for col in ['customer_id', 'order_id']):
    unique_customers = df['customer_id'].nunique()
    unique_orders = df['order_id'].nunique()
    print(f"  • Clients uniques : {unique_customers:,}")
    print(f"  • Commandes uniques : {unique_orders:,}")
    print(f"  • Moyenne commandes/client : {unique_orders/unique_customers:.1f}")

print(f"\n🎉 Le dataset semble prêt pour Dash !")
print(f"💡 Pour charger dans Dash :")
print(f"   df = pd.read_parquet('{file_path}')")
df = pd.read_csv('data/final/merged_dataset.csv')
df.head(8)