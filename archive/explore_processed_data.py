import pandas as pd
import os
import numpy as np
from datetime import datetime

print("=" * 80)
print("🔍 EXPLORATION DES DONNÉES NETTOYÉES (PROCESSED)")
print("=" * 80)

# Chemin du dossier processed
processed_dir = "data/processed"
if not os.path.exists(processed_dir):
    print(f"❌ Dossier '{processed_dir}' non trouvé !")
    print("Veuillez exécuter d'abord le pipeline de nettoyage.")
    exit()

# Liste des fichiers nettoyés
cleaned_files = [f for f in os.listdir(processed_dir) 
                 if f.endswith('.csv') and f.startswith('cleaned_')]
print(f"📁 Fichiers nettoyés trouvés dans '{processed_dir}/':")
for file in cleaned_files:
    print(f"   • {file}")

print("\n" + "=" * 80)

for csv_file in cleaned_files:
    file_path = os.path.join(processed_dir, csv_file)
    table_name = csv_file.replace('cleaned_', '').replace('.csv', '')
    
    print(f"\n📊 ANALYSE DE : {csv_file}")
    print(f"   📋 Table : {table_name.upper()}")
    print("-" * 70)
    
    try:
        # Lire le fichier
        df = pd.read_csv(file_path)
        
        # 1. Informations de base
        print(f"📏 DIMENSIONS : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")
        print(f"💾 Taille mémoire : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        # 2. Colonnes disponibles
        print(f"\n📋 COLONNES DISPONIBLES ({len(df.columns)}) :")
        print("-" * 40)
        for i, col in enumerate(df.columns, 1):
            dtype = str(df[col].dtype)
            unique_count = df[col].nunique()
            print(f"  {i:2}. {col:<25} | Type: {dtype:<12} | Valeurs uniques: {unique_count:,}")
        
        # 3. Types de données détaillés
        print(f"\n🧮 RÉPARTITION DES TYPES DE DONNÉES :")
        dtype_counts = df.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            print(f"   • {str(dtype):<20} : {count:2} colonnes")
        
        # 4. Valeurs nulles
        print(f"\n⚠️  VALEURS NULLES PAR COLONNE :")
        null_counts = df.isnull().sum()
        total_nulls = null_counts.sum()
        total_cells = df.size
        
        if total_nulls > 0:
            null_percentage = (total_nulls / total_cells) * 100
            print(f"   Total : {total_nulls:,} valeurs nulles ({null_percentage:.2f}% des données)")
            print("   Détail par colonne :")
            for col in df.columns:
                null_count = null_counts[col]
                if null_count > 0:
                    col_percentage = (null_count / len(df)) * 100
                    print(f"     • {col:<25} : {null_count:6,} ({col_percentage:6.2f}%)")
        else:
            print(f"   ✅ Aucune valeur nulle détectée")
        
        # 5. Doublons
        duplicates = df.duplicated().sum()
        print(f"\n🔄 DOUBLONS COMPLETS : {duplicates:,}")
        
        # Vérifier les doublons sur les clés potentielles
        key_columns = {
            'orders': ['order_id'],
            'order_details': ['order_detail_id'],
            'products': ['product_id'],
            'customers': ['customer_id']
        }
        
        if table_name in key_columns:
            for key_col in key_columns[table_name]:
                if key_col in df.columns:
                    key_duplicates = df.duplicated(subset=[key_col]).sum()
                    if key_duplicates > 0:
                        print(f"   ⚠  Doublons sur {key_col} : {key_duplicates:,}")
                    else:
                        print(f"   ✅ {key_col} est unique")
        
        # 6. Statistiques descriptives pour les colonnes numériques
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print(f"\n📈 STATISTIQUES NUMÉRIQUES :")
            print("-" * 40)
            stats = df[numeric_cols].describe().round(2)
            print(stats)
            
            # Détecter les valeurs extrêmes
            print(f"\n🎯 VALEURS EXTRÊMES (hors 1.5×IQR) :")
            for col in numeric_cols:
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                if len(outliers) > 0:
                    outlier_pct = (len(outliers) / len(df)) * 100
                    print(f"   • {col:<20} : {len(outliers):,} valeurs ({outlier_pct:.1f}%)")
        
        # 7. Statistiques pour les colonnes catégorielles
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            print(f"\n📊 STATISTIQUES CATÉGORIELLES (top 5) :")
            print("-" * 40)
            for col in categorical_cols[:3]:  # Limiter à 3 pour éviter trop d'output
                if df[col].nunique() < 50:  # Afficher seulement si peu de catégories
                    print(f"\n   {col} :")
                    value_counts = df[col].value_counts().head(5)
                    for value, count in value_counts.items():
                        percentage = (count / len(df)) * 100
                        print(f"     • {str(value)[:30]:<30} : {count:6,} ({percentage:5.1f}%)")
        
        # 8. Vérification des dates
        date_cols = [col for col in df.columns if 'date' in col.lower()]
        if date_cols:
            print(f"\n📅 COLONNES DE DATE :")
            print("-" * 40)
            for col in date_cols:
                if df[col].dtype == 'object':
                    # Essayer de détecter si c'est une date
                    try:
                        date_series = pd.to_datetime(df[col], errors='coerce')
                        valid_dates = date_series.notna().sum()
                        if valid_dates > 0:
                            print(f"   • {col} : {valid_dates:,} dates valides (devrait être converti en datetime)")
                    except:
                        pass
                elif 'datetime' in str(df[col].dtype):
                    min_date = df[col].min()
                    max_date = df[col].max()
                    print(f"   • {col} : de {min_date} à {max_date}")
        
        # 9. Aperçu des données
        print(f"\n👀 APERÇU DES DONNÉES (5 premières lignes) :")
        print("-" * 40)
        print(df.head())
        
        # 10. Vérification de la cohérence des données
        print(f"\n🔍 VÉRIFICATIONS DE COHÉRENCE :")
        print("-" * 40)
        
        # Vérifications spécifiques par table
        if table_name == 'orders':
            if 'order_date' in df.columns and 'shipped_date' in df.columns:
                invalid_shipping = df[df['shipped_date'] < df['order_date']]
                if len(invalid_shipping) > 0:
                    print(f"   ⚠  {len(invalid_shipping)} expéditions avant la commande")
        
        elif table_name == 'order_details':
            if 'quantity' in df.columns:
                negative_qty = df[df['quantity'] <= 0]
                if len(negative_qty) > 0:
                    print(f"   ⚠  {len(negative_qty)} quantités ≤ 0")
            
            if 'discount' in df.columns:
                invalid_discount = df[(df['discount'] < 0) | (df['discount'] > 1)]
                if len(invalid_discount) > 0:
                    print(f"   ⚠  {len(invalid_discount)} remises hors [0,1]")
        
        elif table_name == 'products':
            if 'unit_price' in df.columns:
                negative_price = df[df['unit_price'] < 0]
                if len(negative_price) > 0:
                    print(f"   ⚠  {len(negative_price)} prix négatifs")
        
        print(f"\n✅ Analyse de {table_name} terminée")
        
    except Exception as e:
        print(f"❌ Erreur lors de la lecture : {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)

# Analyse comparative entre original et nettoyé
print("\n" + "=" * 80)
print("📊 COMPARAISON ORIGINAL vs NETTOYÉ")
print("=" * 80)

# Lire le rapport de nettoyage si disponible
report_path = os.path.join(processed_dir, "cleaning_report.md")
if os.path.exists(report_path):
    print(f"\n📋 Rapport de nettoyage disponible : {report_path}")
    
    # Lire les premières lignes du rapport
    with open(report_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()[:20]
        print("\nAperçu du rapport :")
        for line in lines:
            if line.strip():
                print(f"  {line}", end="")
else:
    print("ℹ️  Rapport de nettoyage non trouvé")

# Comparer les tailles
print(f"\n📈 COMPARAISON DES TAILLES :")
print("-" * 40)

original_dir = "data"
for table in ['orders', 'order_details', 'products', 'customers']:
    original_file = os.path.join(original_dir, f"{table}.csv")
    cleaned_file = os.path.join(processed_dir, f"cleaned_{table}.csv")
    
    if os.path.exists(original_file) and os.path.exists(cleaned_file):
        try:
            # Lire seulement les métadonnées pour être rapide
            original_size = os.path.getsize(original_file) / 1024  # KB
            cleaned_size = os.path.getsize(cleaned_file) / 1024    # KB
            
            # Compter les lignes rapidement
            with open(original_file, 'r', encoding='utf-8') as f:
                original_lines = sum(1 for _ in f)
            
            with open(cleaned_file, 'r', encoding='utf-8') as f:
                cleaned_lines = sum(1 for _ in f)
            
            reduction = ((original_lines - cleaned_lines) / original_lines) * 100
            
            print(f"\n{table.upper():<15} :")
            print(f"  Lignes    : {original_lines:8,} → {cleaned_lines:8,} ({reduction:+.1f}%)")
            print(f"  Taille    : {original_size:8.1f} KB → {cleaned_size:8.1f} KB")
            
        except Exception as e:
            print(f"  Erreur pour {table} : {e}")

print("\n" + "=" * 80)
print("🎉 EXPLORATION TERMINÉE")
print("=" * 80)
print("\n📌 Prochaines étapes recommandées :")
print("   1. Vérifier les relations entre tables nettoyées")
print("   2. Faire des jointures pour créer un dataset complet")
print("   3. Démarrer le développement du dashboard Dash")
print("\n💡 Astuce : Exécutez 'python check_relationships.py' pour vérifier les relations")