import pandas as pd
import numpy as np
import os
from datetime import datetime

print("=" * 80)
print("🔍 EXPLORATION COMPLÈTE DU DATASET FUSIONNÉ")
print("=" * 80)

# ------------------------------------------------------------------
# 1. RECHERCHE DU FICHIER FUSIONNÉ
# ------------------------------------------------------------------
print("\n🔎 RECHERCHE DU DATASET FUSIONNÉ")
print("-" * 50)

data_dirs = ["../data/final", "../data/transformed", "../data/processed", "../data"]
dataset_files = []

for data_dir in data_dirs:
    if os.path.exists(data_dir):
        print(f"\n📁 Dossier : {data_dir}/")
        
        for file in os.listdir(data_dir):
            file_path = os.path.join(data_dir, file)
            
            # Filtres pour trouver les datasets fusionnés
            is_dataset = (
                ('merged' in file.lower() or 
                 'fusion' in file.lower() or 
                 'sales' in file.lower() or
                 'complete' in file.lower()) and
                (file.endswith('.parquet') or 
                 file.endswith('.csv') or 
                 file.endswith('.pkl'))
            )
            
            if is_dataset:
                size_mb = os.path.getsize(file_path) / 1024**2 if os.path.exists(file_path) else 0
                dataset_files.append((file_path, size_mb))
                print(f"   ✅ {file} ({size_mb:.1f} MB)")

if not dataset_files:
    print("\n❌ Aucun dataset fusionné trouvé !")
    print("   Cherchez manuellement :")
    manual_paths = [
        "data/final/merged_data.parquet",
        "data/final/merged_data.csv",
        "data/final/sales_dataset.parquet",
        "data/processed/merged_dataset.csv",
        "merged_dataset.csv"
    ]
    
    for path in manual_paths:
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / 1024**2
            dataset_files.append((path, size_mb))
            print(f"   📍 {path} ({size_mb:.1f} MB)")

if not dataset_files:
    print("   ❌ Aucun fichier trouvé. Avez-vous créé le dataset fusionné ?")
    exit()

# Sélectionner le plus gros fichier (probablement le plus complet)
dataset_files.sort(key=lambda x: x[1], reverse=True)
file_path = dataset_files[0][0]

print(f"\n🎯 DATASET SÉLECTIONNÉ : {file_path}")
print(f"   Taille : {dataset_files[0][1]:.1f} MB")

# ------------------------------------------------------------------
# 2. CHARGEMENT INTELLIGENT
# ------------------------------------------------------------------
print("\n📥 CHARGEMENT INTELLIGENT DU DATASET")
print("-" * 50)

try:
    if file_path.endswith('.parquet'):
        print("   Format : Parquet")
        df = pd.read_parquet(file_path)
    elif file_path.endswith('.pkl'):
        print("   Format : Pickle")
        df = pd.read_pickle(file_path)
    elif file_path.endswith('.csv'):
        print("   Format : CSV")
        # Essayer avec différents encodages
        encodings = ['utf-8', 'latin-1', 'ISO-8859-1', 'cp1252']
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding, low_memory=False)
                print(f"   ✓ Encodage : {encoding}")
                break
            except:
                continue
    else:
        print(f"   ❌ Format non supporté : {file_path}")
        exit()
    
    print(f"   ✅ Chargement réussi !")
    
except Exception as e:
    print(f"   ❌ Erreur de chargement : {e}")
    exit()

# ------------------------------------------------------------------
# 3. INFORMATIONS GÉNÉRALES
# ------------------------------------------------------------------
print("\n📊 INFORMATIONS GÉNÉRALES")
print("-" * 50)

print(f"📏 Dimensions : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")
print(f"💾 Taille mémoire : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

# Informations sur les dates de création/modification
file_stats = os.stat(file_path)
created_date = datetime.fromtimestamp(file_stats.st_ctime).strftime('%Y-%m-%d %H:%M')
modified_date = datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M')
print(f"📅 Créé le : {created_date}")
print(f"🔄 Modifié le : {modified_date}")

# ------------------------------------------------------------------
# 4. EXPLORATION DES COLONNES
# ------------------------------------------------------------------
print("\n📋 EXPLORATION DES COLONNES")
print("-" * 50)

print(f"🎯 Nombre total de colonnes : {len(df.columns)}")

# Catégoriser les colonnes
print(f"\n🔧 CATÉGORISATION DES COLONNES :")

# Par type
dtype_counts = df.dtypes.value_counts()
print(f"\n1. PAR TYPE DE DONNÉES :")
for dtype, count in dtype_counts.items():
    print(f"   • {str(dtype):<20} : {count:2} colonnes")

# Par motif de nom
print(f"\n2. PAR MOTIF DE NOM :")

# Chercher les colonnes par motif
patterns = {
    'ID': ['_id', 'id_', 'ID', 'Id'],
    'Date': ['date', 'Date', 'TIME', 'time'],
    'Prix/Montant': ['price', 'Price', 'amount', 'Amount', 'total', 'Total', 'cost', 'Cost'],
    'Quantité': ['quantity', 'Quantity', 'qty', 'Qty'],
    'Nom': ['name', 'Name', 'title', 'Title'],
    'Description': ['desc', 'Desc', 'description', 'Description'],
    'Adresse': ['address', 'Address', 'city', 'City', 'country', 'Country'],
    'Contact': ['email', 'Email', 'phone', 'Phone', 'contact', 'Contact']
}

for pattern_name, keywords in patterns.items():
    matching_cols = []
    for col in df.columns:
        if any(keyword.lower() in col.lower() for keyword in keywords):
            matching_cols.append(col)
    
    if matching_cols:
        print(f"   • {pattern_name:<20} : {len(matching_cols):2} colonnes")

# Afficher toutes les colonnes avec détails
print(f"\n📝 LISTE DÉTAILLÉE DES COLONNES :")
print("-" * 60)

for i, col in enumerate(df.columns, 1):
    dtype = df[col].dtype
    null_count = df[col].isnull().sum()
    null_percentage = (null_count / len(df)) * 100 if len(df) > 0 else 0
    unique_count = df[col].nunique()
    unique_percentage = (unique_count / len(df)) * 100 if len(df) > 0 else 0
    
    # Échantillon de valeur (première non-nulle)
    sample_value = "N/A"
    non_null_values = df[col].dropna()
    if len(non_null_values) > 0:
        sample = str(non_null_values.iloc[0])
        sample_value = sample[:30] + "..." if len(sample) > 30 else sample
    
    print(f"{i:3}. {col:<30} :")
    print(f"        Type      : {dtype}")
    print(f"        Valeurs   : {null_count:,} nulls ({null_percentage:.1f}%)")
    print(f"        Uniques   : {unique_count:,} ({unique_percentage:.1f}%)")
    print(f"        Exemple   : {sample_value}")
    
    if i % 10 == 0 and i < len(df.columns):
        input("\n⏸️  Appuyez sur Entrée pour continuer...")
        print("-" * 60)

# ------------------------------------------------------------------
# 5. ANALYSE DES VALEURS MANQUANTES
# ------------------------------------------------------------------
print("\n⚠️  ANALYSE DES VALEURS MANQUANTES")
print("-" * 50)

total_cells = df.size
total_nulls = df.isnull().sum().sum()
null_percentage = (total_nulls / total_cells) * 100

print(f"📊 Vue d'ensemble :")
print(f"   • Cellules totales : {total_cells:,}")
print(f"   • Valeurs manquantes : {total_nulls:,}")
print(f"   • Pourcentage de manquants : {null_percentage:.2f}%")

if total_nulls > 0:
    # Top 20 colonnes avec le plus de valeurs manquantes
    null_counts = df.isnull().sum()
    top_nulls = null_counts[null_counts > 0].sort_values(ascending=False).head(20)
    
    print(f"\n🔝 TOP 20 COLONNES AVEC VALEURS MANQUANTES :")
    print("-" * 70)
    print(f"{'Colonne':<35} {'Manquants':>12} {'%':>8} {'Type':>15}")
    print("-" * 70)
    
    for col, count in top_nulls.items():
        percentage = (count / len(df)) * 100
        dtype = df[col].dtype
        print(f"{col:<35} {count:12,} {percentage:7.1f}% {str(dtype):>15}")
    
    # Distribution des manquants
    print(f"\n📈 DISTRIBUTION DES MANQUANTS :")
    null_ranges = {
        "Très élevé (>50%)": (top_nulls / len(df) > 0.5).sum(),
        "Élevé (20-50%)": ((top_nulls / len(df) >= 0.2) & (top_nulls / len(df) <= 0.5)).sum(),
        "Modéré (5-20%)": ((top_nulls / len(df) >= 0.05) & (top_nulls / len(df) < 0.2)).sum(),
        "Faible (<5%)": (top_nulls / len(df) < 0.05).sum()
    }
    
    for range_name, count in null_ranges.items():
        print(f"   • {range_name:<20} : {count:3} colonnes")

# ------------------------------------------------------------------
# 6. APERÇU DES DONNÉES
# ------------------------------------------------------------------
print("\n👀 APERÇU DES DONNÉES")
print("-" * 50)

print(f"\n📄 PREMIÈRES LIGNES :")
print("-" * 40)
print(df.head())

print(f"\n📄 DERNIÈRES LIGNES :")
print("-" * 40)
print(df.tail())

print(f"\n🎲 ÉCHANTILLON ALÉATOIRE (10 lignes) :")
print("-" * 40)
print(df.sample(10, random_state=42))

# ------------------------------------------------------------------
# 7. STATISTIQUES DESCRIPTIVES
# ------------------------------------------------------------------
print("\n📈 STATISTIQUES DESCRIPTIVES")
print("-" * 50)

# Colonnes numériques
numeric_cols = df.select_dtypes(include=[np.number]).columns
if len(numeric_cols) > 0:
    print(f"\n🔢 COLONNES NUMÉRIQUES ({len(numeric_cols)}) :")
    print("-" * 40)
    
    # Statistiques pour les 10 premières colonnes numériques
    for i, col in enumerate(numeric_cols[:10], 1):
        print(f"\n{i}. {col} :")
        print(f"   • Min         : {df[col].min():,.2f}")
        print(f"   • Max         : {df[col].max():,.2f}")
        print(f"   • Moyenne     : {df[col].mean():,.2f}")
        print(f"   • Médiane     : {df[col].median():,.2f}")
        print(f"   • Écart-type  : {df[col].std():,.2f}")
        print(f"   • Valeurs nulles : {df[col].isnull().sum():,}")
    
    if len(numeric_cols) > 10:
        print(f"\n   ... et {len(numeric_cols) - 10} autres colonnes numériques")

# Colonnes catégorielles/textuelles
text_cols = df.select_dtypes(include=['object', 'category']).columns
if len(text_cols) > 0:
    print(f"\n📝 COLONNES TEXTUELLES/CATÉGORIELLES ({len(text_cols)}) :")
    print("-" * 40)
    
    # Statistiques pour les 10 premières colonnes textuelles
    for i, col in enumerate(text_cols[:10], 1):
        print(f"\n{i}. {col} :")
        print(f"   • Valeurs uniques : {df[col].nunique():,}")
        print(f"   • Valeur la plus fréquente : {df[col].mode().iloc[0] if not df[col].mode().empty else 'N/A'}")
        print(f"   • Fréquence mode : {df[col].value_counts().iloc[0] if len(df[col].value_counts()) > 0 else 0:,}")
        print(f"   • Valeurs nulles : {df[col].isnull().sum():,}")
    
    if len(text_cols) > 10:
        print(f"\n   ... et {len(text_cols) - 10} autres colonnes textuelles")

# Colonnes datetime
date_cols = [col for col in df.columns if df[col].dtype == 'datetime64[ns]']
if len(date_cols) > 0:
    print(f"\n📅 COLONNES DATE/TIME ({len(date_cols)}) :")
    print("-" * 40)
    
    for i, col in enumerate(date_cols, 1):
        print(f"\n{i}. {col} :")
        print(f"   • Début       : {df[col].min()}")
        print(f"   • Fin         : {df[col].max()}")
        print(f"   • Plage       : {(df[col].max() - df[col].min()).days} jours")
        print(f"   • Valeurs nulles : {df[col].isnull().sum():,}")

# ------------------------------------------------------------------
# 8. VÉRIFICATION DES RELATIONS
# ------------------------------------------------------------------
print("\n🔗 VÉRIFICATION DES RELATIONS")
print("-" * 50)

# Vérifier les clés potentielles
print(f"\n🔑 CLÉS POTENTIELLES (colonnes uniques) :")
potential_keys = []
for col in df.columns:
    if df[col].is_unique:
        potential_keys.append(col)
        print(f"   • {col} : {len(df):,} valeurs uniques (clé primaire potentielle)")

if potential_keys:
    print(f"\n   ✅ {len(potential_keys)} colonnes uniques trouvées")
else:
    print(f"\n   ⚠  Aucune colonne strictement unique")

# Vérifier les doublons
print(f"\n🔄 DOUBLONS :")
duplicate_rows = df.duplicated().sum()
if duplicate_rows > 0:
    print(f"   ⚠  {duplicate_rows:,} lignes dupliquées complètes")
    
    # Afficher un exemple de doublon
    duplicates = df[df.duplicated(keep=False)]
    if len(duplicates) > 0:
        print(f"\n   Exemple de doublon :")
        print(duplicates.head(2))
else:
    print(f"   ✅ Aucune ligne dupliquée complète")

# ------------------------------------------------------------------
# 9. TESTS SPÉCIFIQUES POUR LES DONNÉES DE VENTES
# ------------------------------------------------------------------
print("\n💰 TESTS SPÉCIFIQUES VENTES")
print("-" * 50)

# Vérifier les colonnes attendues pour un dataset de ventes
expected_columns = {
    'orderid': 'Identifiant commande',
    'customerid': 'Identifiant client',
    'productid': 'Identifiant produit',
    'orderdate': 'Date commande',
    'quantity': 'Quantité',
    'unitprice_x': 'Prix unitaire',
    'total_amount': 'Montant total'
}

print(f"\n🎯 COLONNES ATTENDUES POUR UN DATASET DE VENTES :")
print("-" * 60)

found_count = 0
for col, description in expected_columns.items():
    found = False
    
    # Chercher la colonne exacte ou similaire
    if col in df.columns:
        found = True
        print(f"   ✅ {col:<15} : {description}")
    else:
        # Chercher des colonnes similaires
        similar_cols = [c for c in df.columns if col in c.lower()]
        if similar_cols:
            found = True
            print(f"   🔄 {similar_cols[0]:<15} : {description} (similaire à {col})")
        else:
            print(f"   ❌ {'':<15} : {description} ({col} non trouvé)")
    
    if found:
        found_count += 1

print(f"\n   Score : {found_count}/{len(expected_columns)} colonnes trouvées")

# Vérifier les calculs de montants
print(f"\n🧮 VÉRIFICATION DES CALCULS DE MONTANTS :")
if all(col in df.columns for col in ['quantity', 'unit_price']):
    print(f"   ✅ quantity et unit_price présents")
    
    # Vérifier si total_amount existe
    if 'total_amount' in df.columns:
        print(f"   ✅ total_amount présent")
        
        # Vérifier la cohérence du calcul
        if 'discount' in df.columns:
            calculated = df['quantity'] * df['unit_price'] * (1 - df['discount'].fillna(0))
        else:
            calculated = df['quantity'] * df['unit_price']
        
        # Comparer avec total_amount
        comparison = (abs(df['total_amount'] - calculated) < 0.01).all()
        if comparison:
            print(f"   ✅ total_amount cohérent avec quantity × unit_price")
        else:
            print(f"   ⚠  total_amount pourrait être calculé différemment")
    else:
        print(f"   ℹ️  total_amount manquant - peut être calculé")

# ------------------------------------------------------------------
# 10. QUALITÉ GLOBALE
# ------------------------------------------------------------------
print("\n🏆 QUALITÉ GLOBALE DU DATASET")
print("-" * 50)

# Score de qualité
quality_indicators = {
    "Taille raisonnable": len(df) > 1000 and len(df) < 1000000,
    "Colonnes variées": len(df.columns) > 10,
    "Faible % de nulls": null_percentage < 10,
    "Types appropriés": len(date_cols) > 0 or len(numeric_cols) > 5,
    "Clés identifiées": len(potential_keys) > 0,
    "Données temporelles": len(date_cols) > 0,
    "Colonnes ventes essentielles": found_count >= 4
}

print(f"\n📊 INDICATEURS DE QUALITÉ :")
score = 0
for indicator, condition in quality_indicators.items():
    if condition:
        print(f"   ✅ {indicator}")
        score += 1
    else:
        print(f"   ❌ {indicator}")

quality_percentage = (score / len(quality_indicators)) * 100
print(f"\n   Score : {score}/{len(quality_indicators)} ({quality_percentage:.0f}%)")

if quality_percentage >= 80:
    print(f"\n   🎉 EXCELLENT ! Dataset de haute qualité")
elif quality_percentage >= 60:
    print(f"\n   👍 BON ! Dataset utilisable")
else:
    print(f"\n   ⚠  MOYEN ! Dataset nécessite des améliorations")

# ------------------------------------------------------------------
# 11. EXPORT DU RAPPORT
# ------------------------------------------------------------------
print("\n💾 EXPORT DU RAPPORT D'EXPLORATION")
print("-" * 50)

# Créer un dossier pour les rapports
report_dir = "reports"
os.makedirs(report_dir, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
report_path = os.path.join(report_dir, f"exploration_report_{timestamp}.txt")

with open(report_path, 'w', encoding='utf-8') as f:
    f.write("=" * 80 + "\n")
    f.write("📋 RAPPORT D'EXPLORATION DU DATASET FUSIONNÉ\n")
    f.write("=" * 80 + "\n\n")
    
    f.write(f"📅 Généré le : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"📁 Fichier source : {file_path}\n")
    f.write(f"📏 Dimensions : {df.shape[0]:,} lignes × {df.shape[1]} colonnes\n")
    f.write(f"💾 Taille mémoire : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB\n\n")
    
    f.write("📊 QUALITÉ :\n")
    f.write(f"• Score : {score}/{len(quality_indicators)} ({quality_percentage:.0f}%)\n")
    f.write(f"• Valeurs nulles : {null_percentage:.2f}%\n")
    f.write(f"• Doublons : {duplicate_rows:,}\n\n")
    
    f.write("📋 COLONNES DISPONIBLES :\n")
    for i, col in enumerate(df.columns, 1):
        dtype = df[col].dtype
        nulls = df[col].isnull().sum()
        uniques = df[col].nunique()
        f.write(f"{i:3}. {col:<30} : {dtype} | {nulls:,} nulls | {uniques:,} uniques\n")

print(f"   ✅ Rapport sauvegardé : {report_path}")
print(f"   📄 {len(df.columns)} colonnes documentées")

# ------------------------------------------------------------------
# 12. CONCLUSION
# ------------------------------------------------------------------
print("\n" + "=" * 80)
print("🎯 CONCLUSION DE L'EXPLORATION")
print("=" * 80)

print(f"\n✅ DATASET ANALYSÉ AVEC SUCCÈS")
print(f"   • Fichier : {os.path.basename(file_path)}")
print(f"   • Lignes : {df.shape[0]:,}")
print(f"   • Colonnes : {df.shape[1]}")
print(f"   • Qualité : {quality_percentage:.0f}%")

print(f"\n💡 RECOMMANDATIONS :")
if null_percentage > 20:
    print("   • ⚠  Trop de valeurs manquantes - considérez un nettoyage")
if duplicate_rows > 0:
    print("   • ⚠  Doublons détectés - à supprimer avant analyse")
if found_count < 4:
    print("   • ⚠  Colonnes de ventes essentielles manquantes")

print(f"\n🚀 PROCHAINES ÉTAPES :")
print("   1. Utiliser ce dataset pour créer des visualisations Dash")
print("   2. Explorer les relations entre variables")
print("   3. Créer des indicateurs clés de performance (KPI)")

print(f"\n" + "=" * 80)
print("🔍 EXPLORATION TERMINÉE - PRÊT POUR L'ANALYSE !")
print("=" * 80)