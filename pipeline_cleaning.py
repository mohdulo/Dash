import pandas as pd
import os
import json
from datetime import datetime
from cleaners import TableCleaners

class DataCleaningPipeline:
    def __init__(self, input_dir="data", output_dir="data/processed"):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.raw_data = {}
        self.cleaned_data = {}
        self.metadata = {}
        
        # Créer le dossier de sortie
        os.makedirs(output_dir, exist_ok=True)
    
    def run_pipeline(self):
        """Exécute le pipeline complet de nettoyage"""
        print("=" * 80)
        print("🚀 DÉMARRAGE DU PIPELINE DE NETTOYAGE DES DONNÉES")
        print("=" * 80)
        
        # 1. Chargement des données
        self._load_raw_data()
        
        # 2. Nettoyage des tables individuelles
        self._clean_individual_tables()
        
        # 3. Validation des données
        self._validate_cleaned_data()
        
        # 4. Sauvegarde des données nettoyées
        self._save_cleaned_data()
        
        # 5. Génération du rapport
        self._generate_cleaning_report()
        
        print("\n" + "=" * 80)
        print("✅ PIPELINE TERMINÉ AVEC SUCCÈS")
        print("=" * 80)
    
    def _load_raw_data(self):
        """Charge les données brutes"""
        print("\n📥 ÉTAPE 1 : CHARGEMENT DES DONNÉES BRUTES")
        print("-" * 40)
        
        csv_files = [f for f in os.listdir(self.input_dir) 
                    if f.endswith('.csv') and not f.startswith('processed_')]
        
        for csv_file in csv_files:
            table_name = csv_file.replace('.csv', '')
            file_path = os.path.join(self.input_dir, csv_file)
            
            print(f"   📄 Chargement : {table_name}")
            self.raw_data[table_name] = pd.read_csv(file_path)
            
            # Enregistrer les métadonnées initiales
            df = self.raw_data[table_name]
            self.metadata[table_name] = {
                'original_rows': len(df),
                'original_columns': len(df.columns),
                'original_memory_mb': df.memory_usage(deep=True).sum() / 1024**2,
                'original_null_count': df.isnull().sum().sum(),
                'original_duplicates': df.duplicated().sum()
            }
        
        print(f"\n   ✅ {len(self.raw_data)} tables chargées")
    
    def _clean_individual_tables(self):
        """Nettoie chaque table individuellement"""
        print("\n🧹 ÉTAPE 2 : NETTOYAGE DES TABLES INDIVIDUELLES")
        print("-" * 40)
        
        cleaner_methods = {
            'orders': TableCleaners.clean_orders,
            'order_details': TableCleaners.clean_order_details,
            'products': TableCleaners.clean_products,
            'customers': TableCleaners.clean_customers
        }
        
        for table_name, df in self.raw_data.items():
            print(f"\n   🔧 Traitement : {table_name}")
            
            if table_name in cleaner_methods:
                clean_method = cleaner_methods[table_name]
                self.cleaned_data[table_name] = clean_method(df)
                
                # Enregistrer les métadonnées après nettoyage
                df_clean = self.cleaned_data[table_name]
                self.metadata[table_name].update({
                    'cleaned_rows': len(df_clean),
                    'cleaned_columns': len(df_clean.columns),
                    'cleaned_memory_mb': df_clean.memory_usage(deep=True).sum() / 1024**2,
                    'cleaned_null_count': df_clean.isnull().sum().sum(),
                    'cleaned_duplicates': df_clean.duplicated().sum(),
                    'cleaning_date': datetime.now().isoformat()
                })
            else:
                print(f"   ⚠  Aucune méthode de nettoyage définie pour {table_name}")
                self.cleaned_data[table_name] = df
    
    def _validate_cleaned_data(self):
        """Valide la qualité des données nettoyées"""
        print("\n🔍 ÉTAPE 3 : VALIDATION DES DONNÉES NETTOYÉES")
        print("-" * 40)
        
        validation_results = {}
        
        for table_name, df in self.cleaned_data.items():
            print(f"\n   📊 Validation : {table_name}")
            
            issues = []
            
            # 1. Vérifier les clés primaires
            if table_name == 'orders' and 'order_id' in df.columns:
                if not df['order_id'].is_unique:
                    issues.append("order_id n'est pas unique")
            
            elif table_name == 'customers' and 'customer_id' in df.columns:
                if not df['customer_id'].is_unique:
                    issues.append("customer_id n'est pas unique")
            
            # 2. Vérifier les valeurs nulles dans les colonnes critiques
            critical_columns = {
                'orders': ['order_id', 'order_date'],
                'order_details': ['order_id', 'product_id', 'quantity'],
                'products': ['product_id', 'product_name'],
                'customers': ['customer_id', 'company_name']
            }
            
            if table_name in critical_columns:
                for col in critical_columns[table_name]:
                    if col in df.columns:
                        null_count = df[col].isnull().sum()
                        if null_count > 0:
                            issues.append(f"{col} : {null_count} valeurs nulles")
            
            # 3. Vérifier les plages de valeurs
            if table_name == 'order_details' and 'quantity' in df.columns:
                if (df['quantity'] <= 0).any():
                    issues.append("Certaines quantités sont ≤ 0")
            
            # 4. Vérifier la cohérence des dates
            if table_name == 'orders':
                date_cols = [col for col in df.columns if 'date' in col]
                for col in date_cols:
                    if df[col].dtype == 'datetime64[ns]':
                        future_dates = df[col] > pd.Timestamp.now()
                        if future_dates.any():
                            issues.append(f"{col} : dates futures détectées")
            
            validation_results[table_name] = {
                'has_issues': len(issues) > 0,
                'issues': issues,
                'is_valid': len(issues) == 0
            }
            
            if issues:
                print(f"      ❗ Problèmes trouvés :")
                for issue in issues:
                    print(f"         • {issue}")
            else:
                print(f"      ✅ Aucun problème détecté")
        
        self.validation_results = validation_results
    
    def _save_cleaned_data(self):
        """Sauvegarde les données nettoyées"""
        print("\n💾 ÉTAPE 4 : SAUVEGARDE DES DONNÉES NETTOYÉES")
        print("-" * 40)
        
        for table_name, df in self.cleaned_data.items():
            # Sauvegarde en CSV
            csv_path = os.path.join(self.output_dir, f"cleaned_{table_name}.csv")
            df.to_csv(csv_path, index=False)
            
            # Sauvegarde en Parquet (plus efficace)
            parquet_path = os.path.join(self.output_dir, f"cleaned_{table_name}.parquet")
            df.to_parquet(parquet_path, index=False)
            
            print(f"   ✅ {table_name} :")
            print(f"      • CSV : {csv_path}")
            print(f"      • Parquet : {parquet_path}")
            print(f"      • {len(df)} lignes, {len(df.columns)} colonnes")
        
        # Sauvegarde des métadonnées
        metadata_path = os.path.join(self.output_dir, "cleaning_metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, default=str)
        
        print(f"\n   📋 Métadonnées sauvegardées : {metadata_path}")
    
    def _generate_cleaning_report(self):
        """Génère un rapport de nettoyage"""
        print("\n📊 ÉTAPE 5 : GÉNÉRATION DU RAPPORT")
        print("-" * 40)
        
        report_path = os.path.join(self.output_dir, "cleaning_report.md")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("# 📋 Rapport de Nettoyage des Données\n\n")
            f.write(f"**Date de génération** : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Résumé global
            f.write("## 📈 Résumé Global\n\n")
            f.write("| Table | Lignes avant | Lignes après | Colonnes | Réduction nuls |\n")
            f.write("|-------|-------------|--------------|----------|----------------|\n")
            
            total_null_reduction = 0
            for table_name in self.metadata.keys():
                meta = self.metadata[table_name]
                null_reduction = meta['original_null_count'] - meta['cleaned_null_count']
                total_null_reduction += null_reduction
                
                f.write(f"| {table_name} | "
                       f"{meta['original_rows']:,} | "
                       f"{meta['cleaned_rows']:,} | "
                       f"{meta['cleaned_columns']} | "
                       f"{null_reduction:,} |\n")
            
            f.write(f"\n**Total des valeurs nulles supprimées** : {total_null_reduction:,}\n\n")
            
            # Détails par table
            f.write("## 📊 Détails par Table\n\n")
            
            for table_name, df in self.cleaned_data.items():
                f.write(f"### 🗂️ {table_name.upper()}\n\n")
                
                # Statistiques
                meta = self.metadata[table_name]
                f.write(f"- **Lignes** : {meta['original_rows']:,} → {meta['cleaned_rows']:,} ")
                f.write(f"({((meta['original_rows'] - meta['cleaned_rows']) / meta['original_rows'] * 100):.1f}% de changement)\n")
                f.write(f"- **Valeurs nulles** : {meta['original_null_count']:,} → {meta['cleaned_null_count']:,}\n")
                f.write(f"- **Doublons supprimés** : {meta['original_duplicates']:,}\n")
                f.write(f"- **Mémoire** : {meta['original_memory_mb']:.2f} MB → {meta['cleaned_memory_mb']:.2f} MB\n\n")
                
                # Colonnes
                f.write("**Colonnes après nettoyage** :\n\n")
                for col in df.columns:
                    dtype = str(df[col].dtype)
                    unique = df[col].nunique()
                    nulls = df[col].isnull().sum()
                    f.write(f"- `{col}` : {dtype} | {unique} valeurs uniques | {nulls} nulls\n")
                
                f.write("\n" + "-" * 50 + "\n\n")
            
            # Problèmes identifiés
            f.write("## ⚠️  Problèmes Identifiés\n\n")
            
            has_problems = False
            for table_name, validation in self.validation_results.items():
                if validation['issues']:
                    has_problems = True
                    f.write(f"### {table_name.upper()}\n\n")
                    for issue in validation['issues']:
                        f.write(f"- ❗ {issue}\n")
                    f.write("\n")
            
            if not has_problems:
                f.write("✅ Aucun problème majeur identifié.\n\n")
            
            # Recommendations
            f.write("## 🎯 Recommendations\n\n")
            f.write("1. **Vérifier les relations** entre tables avant jointure\n")
            f.write("2. **Valider les clés étrangères** entre order_details, orders, products et customers\n")
            f.write("3. **Créer des index** sur les colonnes fréquemment utilisées pour les jointures\n")
            f.write("4. **Considérer la normalisation** si nécessaire pour les analyses spécifiques\n")
        
        print(f"   ✅ Rapport généré : {report_path}")
        
        # Afficher un aperçu du rapport
        print(f"\n   👀 Aperçu du rapport :")
        print(f"      • Résumé global des transformations")
        print(f"      • Détails par table")
        print(f"      • Problèmes identifiés")
        print(f"      • Recommendations")
    
    def get_summary(self):
        """Retourne un résumé du nettoyage"""
        summary = {
            'total_tables': len(self.cleaned_data),
            'tables_processed': list(self.cleaned_data.keys()),
            'total_rows_before': sum(m['original_rows'] for m in self.metadata.values()),
            'total_rows_after': sum(m['cleaned_rows'] for m in self.metadata.values()),
            'total_null_reduction': sum(m['original_null_count'] - m['cleaned_null_count'] 
                                      for m in self.metadata.values())
        }
        return summary

# Fonction principale
if __name__ == "__main__":
    # Initialiser et exécuter le pipeline
    pipeline = DataCleaningPipeline(
        input_dir="data",
        output_dir="data/processed"
    )
    
    pipeline.run_pipeline()
    
    # Afficher le résumé
    summary = pipeline.get_summary()
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ FINAL")
    print("=" * 80)
    print(f"📁 Tables traitées : {summary['total_tables']}")
    print(f"📈 Lignes totales avant : {summary['total_rows_before']:,}")
    print(f"📉 Lignes totales après : {summary['total_rows_after']:,}")
    print(f"🧹 Valeurs nulles supprimées : {summary['total_null_reduction']:,}")
    
    print(f"\n🎉 Données nettoyées disponibles dans 'data/processed/'")
    print("   Vous pouvez maintenant procéder aux jointures !")