import pandas as pd
import os

print("=" * 80)
print("🔍 VÉRIFICATION DES TYPES DE DONNÉES AVANT JOINTURE")
print("=" * 80)

processed_dir = "data/processed"
tables = {}

# Charger toutes les tables
for file in os.listdir(processed_dir):
    if file.endswith('.csv') and file.startswith('cleaned_'):
        table_name = file.replace('cleaned_', '').replace('.csv', '')
        file_path = os.path.join(processed_dir, file)
        
        # Lire avec détection automatique des dates
        tables[table_name] = pd.read_csv(
            file_path,
            parse_dates=True,  # Essaie de parser les dates automatiquement
            infer_datetime_format=True
        )
        
        print(f"\n📊 TABLE : {table_name.upper()}")
        print("-" * 40)
        print("Colonnes et types :")
        for col in tables[table_name].columns:
            dtype = tables[table_name][col].dtype
            sample = tables[table_name][col].iloc[0] if len(tables[table_name]) > 0 else "N/A"
            print(f"  • {col:<25} : {dtype} | Ex: {str(sample)[:30]}")