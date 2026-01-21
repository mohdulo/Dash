import pandas as pd
import os

print("=" * 60)
print("EXPLORATION DES DONNÉES CSV")
print("=" * 60)

# Liste des fichiers dans data/
data_dir = "data"
csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
print(f"📁 Fichiers trouvés dans '{data_dir}/': {csv_files}")

print("\n" + "=" * 60)

for csv_file in csv_files:
    file_path = os.path.join(data_dir, csv_file)
    
    print(f"\n📄 ANALYSE DE : {csv_file}")
    print("-" * 40)
    
    try:
        # Lire les premières lignes
        df = pd.read_csv(file_path, nrows=5)
        
        # Afficher les infos de base
        print(f"📏 Dimensions : {df.shape[0]} lignes x {df.shape[1]} colonnes")
        print("\n📋 Colonnes disponibles :")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i:2}. {col}")
        
        print(f"\n🔍 Aperçu des données :")
        print(df.head())
        
        # Infos sur les types de données
        full_df = pd.read_csv(file_path)
        print(f"\n🧮 Types de données :")
        print(full_df.dtypes)
        
        # Vérifier les valeurs nulles
        print(f"\n⚠️  Valeurs nulles par colonne :")
        print(full_df.isnull().sum())
        
    except Exception as e:
        print(f"❌ Erreur lors de la lecture : {e}")
    
    print("\n" + "=" * 60)