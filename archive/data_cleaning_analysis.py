import pandas as pd
import numpy as np
import os
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

class DataCleaner:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.raw_data = {}
        self.cleaned_data = {}
        self.report = {}
        
    def load_all_data(self):
        """Charge toutes les tables CSV"""
        print("=" * 70)
        print("📂 CHARGEMENT DES DONNÉES BRUTES")
        print("=" * 70)
        
        for file in os.listdir(self.data_dir):
            if file.endswith('.csv') and not file.startswith('processed_'):
                table_name = file.replace('.csv', '')
                file_path = os.path.join(self.data_dir, file)
                
                print(f"\n📄 Chargement : {table_name}")
                self.raw_data[table_name] = pd.read_csv(file_path)
                
                df = self.raw_data[table_name]
                print(f"   Dimensions : {df.shape[0]} lignes x {df.shape[1]} colonnes")
                print(f"   Mémoire : {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        return self.raw_data
    
    def generate_detailed_report(self):
        """Génère un rapport détaillé pour chaque table"""
        print("\n" + "=" * 70)
        print("📊 RAPPORT D'ANALYSE DES DONNÉES")
        print("=" * 70)
        
        for table_name, df in self.raw_data.items():
            print(f"\n{'='*50}")
            print(f"📋 TABLE : {table_name.upper()}")
            print(f"{'='*50}")
            
            self.report[table_name] = {
                'original_shape': df.shape,
                'columns': list(df.columns),
                'dtypes': df.dtypes.to_dict(),
                'null_values': df.isnull().sum().to_dict(),
                'duplicates': df.duplicated().sum(),
                'memory_usage': df.memory_usage(deep=True).sum() / 1024**2
            }
            
            # Afficher les statistiques
            print(f"\n📏 Dimensions : {df.shape[0]} lignes x {df.shape[1]} colonnes")
            print(f"💾 Mémoire utilisée : {self.report[table_name]['memory_usage']:.2f} MB")
            print(f"🔄 Duplicatas : {self.report[table_name]['duplicates']}")
            
            # Valeurs nulles
            null_counts = df.isnull().sum()
            total_cells = df.size
            null_percentage = (null_counts.sum() / total_cells) * 100
            
            print(f"\n⚠️  VALEURS NULLES :")
            print(f"   Total : {null_counts.sum()} ({null_percentage:.2f}%)")
            if null_counts.sum() > 0:
                for col, count in null_counts[null_counts > 0].items():
                    percentage = (count / len(df)) * 100
                    print(f"   • {col}: {count} valeurs ({percentage:.2f}%)")
            
            # Types de données
            print(f"\n🔧 TYPES DE DONNÉES :")
            for col, dtype in df.dtypes.items():
                unique_count = df[col].nunique()
                print(f"   • {col:<20} : {str(dtype):<10} | {unique_count} valeurs uniques")
            
            # Aperçu statistique pour numériques
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                print(f"\n📈 STATISTIQUES NUMÉRIQUES :")
                print(df[numeric_cols].describe().round(2))
            
            # Aperçu des premières lignes
            print(f"\n👀 APERÇU (3 premières lignes) :")
            print(df.head(3))
            
            # Identifier les problèmes potentiels
            self._identify_problems(table_name, df)
    
    def _identify_problems(self, table_name, df):
        """Identifie les problèmes potentiels dans les données"""
        print(f"\n🔍 PROBLÈMES IDENTIFIÉS :")
        problems = []
        
        # 1. Colonnes avec trop de valeurs nulles (>30%)
        for col in df.columns:
            null_pct = (df[col].isnull().sum() / len(df)) * 100
            if null_pct > 30:
                problems.append(f"   • {col} : {null_pct:.1f}% de valeurs nulles")
        
        # 2. Colonnes avec une seule valeur
        for col in df.columns:
            if df[col].nunique() == 1:
                problems.append(f"   • {col} : Une seule valeur unique")
        
        # 3. Types de données potentiellement incorrects
        date_pattern_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
        for col in date_pattern_cols:
            if df[col].dtype == 'object':
                # Essayer de convertir en datetime
                try:
                    pd.to_datetime(df[col], errors='coerce')
                    problems.append(f"   • {col} : Devrait être datetime, actuellement object")
                except:
                    pass
        
        # 4. Valeurs aberrantes potentielles dans les numériques
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
            if len(outliers) > 0:
                outlier_pct = (len(outliers) / len(df)) * 100
                if outlier_pct > 5:  # Seulement si >5%
                    problems.append(f"   • {col} : {len(outliers)} valeurs aberrantes ({outlier_pct:.1f}%)")
        
        if problems:
            for problem in problems:
                print(problem)
        else:
            print("   ✓ Aucun problème majeur identifié")