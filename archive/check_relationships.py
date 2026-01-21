import pandas as pd
import os

print("=" * 80)
print("🔗 VÉRIFICATION DES RELATIONS ENTRE TABLES NETTOYÉES")
print("=" * 80)

processed_dir = "data/processed"

# Charger toutes les tables nettoyées
tables = {}
for file in os.listdir(processed_dir):
    if file.endswith('.csv') and file.startswith('cleaned_'):
        table_name = file.replace('cleaned_', '').replace('.csv', '')
        tables[table_name] = pd.read_csv(os.path.join(processed_dir, file))
        print(f"✓ {table_name} chargé ({len(tables[table_name]):,} lignes)")

print("\n" + "=" * 80)
print("🎯 VÉRIFICATION DES CLÉS ÉTRANGÈRES")
print("=" * 80)

# Définir les relations attendues
expected_relations = {
    'order_details': {
        'order_id': 'orders',
        'product_id': 'products'
    },
    'orders': {
        'customer_id': 'customers'
    }
}

all_issues = []

for source_table, relations in expected_relations.items():
    if source_table in tables:
        print(f"\n📊 Table source : {source_table.upper()}")
        print("-" * 40)
        
        for fk_column, target_table in relations.items():
            if fk_column in tables[source_table].columns and target_table in tables:
                print(f"\n  🔗 {fk_column} → {target_table}.{fk_column}")
                
                # Vérifier les valeurs nulles dans la clé étrangère
                null_fk = tables[source_table][fk_column].isnull().sum()
                if null_fk > 0:
                    print(f"     ⚠  {null_fk:,} valeurs nulles dans {fk_column}")
                    all_issues.append(f"{source_table}.{fk_column} : {null_fk} valeurs nulles")
                
                # Vérifier l'intégrité référentielle
                source_values = set(tables[source_table][fk_column].dropna().unique())
                target_values = set(tables[target_table][fk_column].unique())
                
                # Valeurs orphelines (présentes dans source mais pas dans target)
                orphan_values = source_values - target_values
                if orphan_values:
                    print(f"     ❗ {len(orphan_values):,} valeurs orphelines")
                    print(f"        Exemples : {list(orphan_values)[:5]}")
                    all_issues.append(f"{source_table}.{fk_column} : {len(orphan_values)} valeurs orphelines")
                else:
                    print(f"     ✅ Toutes les valeurs référencent {target_table}")
                
                # Couverture
                coverage = (len(source_values.intersection(target_values)) / len(source_values)) * 100
                print(f"     📊 Couverture : {coverage:.1f}%")
            else:
                print(f"\n  ⚠  Relation non vérifiable :")
                print(f"     {fk_column} dans {source_table} → {target_table}")
                if fk_column not in tables[source_table].columns:
                    print(f"     (Colonne {fk_column} non trouvée dans {source_table})")
                if target_table not in tables:
                    print(f"     (Table {target_table} non trouvée)")

print("\n" + "=" * 80)
print("📈 STATISTIQUES DE JOINTURE POTENTIELLES")
print("=" * 80)

# Simuler les jointures pour voir les tailles
if all(table in tables for table in ['orders', 'order_details', 'products', 'customers']):
    # Jointure orders + order_details
    merged_od = pd.merge(
        tables['order_details'],
        tables['orders'],
        on='order_id',
        how='inner',
        validate='many_to_one'
    )
    print(f"\n📦 orders + order_details :")
    print(f"   Lignes : {len(tables['order_details']):,} → {len(merged_od):,}")
    print(f"   Ratio  : {len(merged_od)/len(tables['order_details'])*100:.1f}% des lignes conservées")
    
    # Ajouter products
    merged_odp = pd.merge(
        merged_od,
        tables['products'],
        on='product_id',
        how='inner',
        suffixes=('_order', '_product')
    )
    print(f"\n📦 + products :")
    print(f"   Lignes : {len(merged_od):,} → {len(merged_odp):,}")
    print(f"   Ratio  : {len(merged_odp)/len(merged_od)*100:.1f}% des lignes conservées")
    
    # Ajouter customers
    merged_complete = pd.merge(
        merged_odp,
        tables['customers'],
        on='customer_id',
        how='inner'
    )
    print(f"\n📦 + customers (dataset complet) :")
    print(f"   Lignes finales : {len(merged_complete):,}")
    print(f"   Colonnes finales : {len(merged_complete.columns)}")
    
    # Aperçu des colonnes du dataset complet
    print(f"\n👀 Colonnes du dataset complet :")
    for i, col in enumerate(merged_complete.columns, 1):
        print(f"   {i:2}. {col}")

print("\n" + "=" * 80)
print("📋 RÉSUMÉ DES PROBLÈMES")
print("=" * 80)

if all_issues:
    print("❌ Problèmes identifiés :")
    for issue in all_issues:
        print(f"   • {issue}")
    print(f"\n💡 Recommandation : Corriger ces problèmes avant de créer le dashboard.")
else:
    print("✅ Aucun problème majeur identifié !")
    print("🎉 Les données sont prêtes pour la création du dashboard.")

print("\n" + "=" * 80)
print("🚀 PROCHAINES ÉTAPES")
print("=" * 80)
print("""
1. Si des problèmes sont identifiés, les corriger
2. Créer un dataset fusionné pour le dashboard :
   python create_merged_dataset.py
3. Démarrer le développement de l'application Dash
""")