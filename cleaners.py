import pandas as pd
import numpy as np
from datetime import datetime

class TableCleaners:
    
    @staticmethod
    def clean_orders(df):
        """
        Nettoyage de la table orders
        """
        print("\n🧹 NETTOYAGE DE ORDERS...")
        
        # Copie pour éviter les modifications accidentelles
        df_clean = df.copy()
        changes_log = []
        
        # 1. Standardiser les noms de colonnes
        df_clean.columns = [col.strip().lower().replace(' ', '_') for col in df_clean.columns]
        changes_log.append("✓ Noms de colonnes standardisés")
        
        # 2. Gestion des dates
        date_columns = [col for col in df_clean.columns if 'date' in col]
        for col in date_columns:
            if df_clean[col].dtype == 'object':
                try:
                    df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
                    changes_log.append(f"✓ Colonne {col} convertie en datetime")
                except Exception as e:
                    changes_log.append(f"⚠  Échec conversion {col} : {e}")
        
        # 3. Vérification de la cohérence des dates
        if 'order_date' in df_clean.columns and 'shipped_date' in df_clean.columns:
            # Vérifier que shipped_date >= order_date
            invalid_dates = df_clean[df_clean['shipped_date'] < df_clean['order_date']]
            if len(invalid_dates) > 0:
                changes_log.append(f"⚠  {len(invalid_dates)} dates d'expédition avant commande")
                # On pourrait corriger, mais pour l'instant on note juste
        
        # 4. Gestion des valeurs nulles
        null_before = df_clean.isnull().sum().sum()
        
        # Pour order_id - ne peut pas être nul
        if 'order_id' in df_clean.columns:
            df_clean = df_clean.dropna(subset=['order_id'])
        
        # Pour les autres colonnes, stratégies différentes
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df_clean[col].isnull().sum() > 0:
                # Remplacer par la médiane si <10% de valeurs nulles
                null_pct = (df_clean[col].isnull().sum() / len(df_clean)) * 100
                if null_pct < 10:
                    df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                    changes_log.append(f"✓ {col} : valeurs nulles remplacées par médiane")
                else:
                    changes_log.append(f"⚠  {col} : {null_pct:.1f}% valeurs nulles - à traiter")
        
        null_after = df_clean.isnull().sum().sum()
        changes_log.append(f"✓ Valeurs nulles : {null_before} → {null_after}")
        
        # 5. Vérifier les doublons
        duplicates = df_clean.duplicated().sum()
        if duplicates > 0:
            df_clean = df_clean.drop_duplicates()
            changes_log.append(f"✓ {duplicates} doublons supprimés")
        
        # 6. Vérifier les valeurs aberrantes pour les colonnes numériques
        if 'freight' in df_clean.columns:
            q1 = df_clean['freight'].quantile(0.25)
            q3 = df_clean['freight'].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 3 * iqr  # 3*IQR pour être moins strict
            upper_bound = q3 + 3 * iqr
            
            outliers = df_clean[(df_clean['freight'] < lower_bound) | (df_clean['freight'] > upper_bound)]
            if len(outliers) > 0:
                # Cap les valeurs extrêmes au 99e percentile
                upper_limit = df_clean['freight'].quantile(0.99)
                df_clean['freight'] = df_clean['freight'].clip(upper=upper_limit)
                changes_log.append(f"✓ Valeurs extrêmes de freight corrigées")
        
        # 7. Ajouter des colonnes calculées si nécessaire
        if 'order_date' in df_clean.columns:
            df_clean['order_year'] = df_clean['order_date'].dt.year
            df_clean['order_month'] = df_clean['order_date'].dt.month
            df_clean['order_day'] = df_clean['order_date'].dt.day
            df_clean['order_weekday'] = df_clean['order_date'].dt.day_name()
            changes_log.append("✓ Colonnes temporelles ajoutées")
        
        print(f"   ✓ {len(changes_log)} transformations appliquées")
        for log in changes_log:
            print(f"      {log}")
        
        return df_clean
    
    @staticmethod
    def clean_order_details(df):
        """
        Nettoyage de la table order_details
        """
        print("\n🧹 NETTOYAGE DE ORDER_DETAILS...")
        
        df_clean = df.copy()
        changes_log = []
        
        # 1. Standardiser les noms de colonnes
        df_clean.columns = [col.strip().lower().replace(' ', '_') for col in df_clean.columns]
        changes_log.append("✓ Noms de colonnes standardisés")
        
        # 2. Vérifier les clés étrangères
        required_cols = ['order_id', 'product_id']
        for col in required_cols:
            if col in df_clean.columns:
                # Vérifier les valeurs nulles
                null_count = df_clean[col].isnull().sum()
                if null_count > 0:
                    df_clean = df_clean.dropna(subset=[col])
                    changes_log.append(f"✓ {col} : {null_count} valeurs nulles supprimées")
        
        # 3. Vérifier les valeurs numériques
        numeric_cols = ['quantity', 'unit_price', 'discount']
        for col in numeric_cols:
            if col in df_clean.columns:
                # Remplacer les valeurs négatives par 0
                negative_count = (df_clean[col] < 0).sum()
                if negative_count > 0:
                    df_clean.loc[df_clean[col] < 0, col] = 0
                    changes_log.append(f"✓ {col} : {negative_count} valeurs négatives corrigées")
                
                # Gérer les valeurs nulles
                if df_clean[col].isnull().sum() > 0:
                    if col == 'discount':
                        df_clean[col] = df_clean[col].fillna(0)
                        changes_log.append(f"✓ {col} : valeurs nulles remplacées par 0")
                    else:
                        df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                        changes_log.append(f"✓ {col} : valeurs nulles remplacées par médiane")
        
        # 4. Calculer le montant total
        if all(col in df_clean.columns for col in ['quantity', 'unit_price', 'discount']):
            df_clean['total_amount'] = df_clean['quantity'] * df_clean['unit_price'] * (1 - df_clean['discount'])
            changes_log.append("✓ Colonne total_amount calculée")
        
        # 5. Vérifier la cohérence des quantités
        if 'quantity' in df_clean.columns:
            # Quantités trop grandes
            large_quantities = df_clean[df_clean['quantity'] > 1000]
            if len(large_quantities) > 0:
                changes_log.append(f"⚠  {len(large_quantities)} quantités > 1000")
        
        # 6. Gérer les doublons
        if 'order_detail_id' in df_clean.columns:
            duplicates = df_clean.duplicated(subset=['order_detail_id']).sum()
            if duplicates > 0:
                df_clean = df_clean.drop_duplicates(subset=['order_detail_id'])
                changes_log.append(f"✓ {duplicates} doublons sur order_detail_id supprimés")
        
        print(f"   ✓ {len(changes_log)} transformations appliquées")
        for log in changes_log:
            print(f"      {log}")
        
        return df_clean
    
    @staticmethod
    def clean_products(df):
        """
        Nettoyage de la table products
        """
        print("\n🧹 NETTOYAGE DE PRODUCTS...")
        
        df_clean = df.copy()
        changes_log = []
        
        # 1. Standardiser les noms de colonnes
        df_clean.columns = [col.strip().lower().replace(' ', '_') for col in df_clean.columns]
        changes_log.append("✓ Noms de colonnes standardisés")
        
        # 2. Gestion des textes
        text_cols = [col for col in df_clean.columns if df_clean[col].dtype == 'object']
        for col in text_cols:
            # Supprimer les espaces en début/fin
            df_clean[col] = df_clean[col].str.strip()
            # Standardiser la casse pour les catégories
            if 'category' in col or 'name' in col:
                df_clean[col] = df_clean[col].str.title()
        
        # 3. Gestion des valeurs numériques
        numeric_cols = ['unit_price', 'units_in_stock', 'units_on_order']
        for col in numeric_cols:
            if col in df_clean.columns:
                # Remplacer les valeurs négatives
                negative_count = (df_clean[col] < 0).sum()
                if negative_count > 0:
                    df_clean.loc[df_clean[col] < 0, col] = 0
                    changes_log.append(f"✓ {col} : {negative_count} valeurs négatives corrigées")
                
                # Gérer les valeurs nulles
                if df_clean[col].isnull().sum() > 0:
                    if col == 'units_in_stock':
                        df_clean[col] = df_clean[col].fillna(0)
                    else:
                        df_clean[col] = df_clean[col].fillna(df_clean[col].median())
                    changes_log.append(f"✓ {col} : valeurs nulles traitées")
        
        # 4. Calculer des métriques
        if 'units_in_stock' in df_clean.columns and 'units_on_order' in df_clean.columns:
            df_clean['total_available'] = df_clean['units_in_stock'] + df_clean['units_on_order']
            changes_log.append("✓ Colonne total_available calculée")
        
        # 5. Catégoriser les prix
        if 'unit_price' in df_clean.columns:
            bins = [0, 10, 50, 100, 500, float('inf')]
            labels = ['Très bas', 'Bas', 'Moyen', 'Élevé', 'Très élevé']
            df_clean['price_category'] = pd.cut(df_clean['unit_price'], bins=bins, labels=labels)
            changes_log.append("✓ Catégories de prix créées")
        
        # 6. Gérer les produits obsolètes
        if 'discontinued' in df_clean.columns:
            discontinued_count = df_clean['discontinued'].sum()
            changes_log.append(f"✓ {discontinued_count} produits discontinués identifiés")
        
        print(f"   ✓ {len(changes_log)} transformations appliquées")
        for log in changes_log:
            print(f"      {log}")
        
        return df_clean
    
    @staticmethod
    def clean_customers(df):
        """
        Nettoyage de la table customers
        """
        print("\n🧹 NETTOYAGE DE CUSTOMERS...")
        
        df_clean = df.copy()
        changes_log = []
        
        # 1. Standardiser les noms de colonnes
        df_clean.columns = [col.strip().lower().replace(' ', '_') for col in df_clean.columns]
        changes_log.append("✓ Noms de colonnes standardisés")
        
        # 2. Nettoyer les données textuelles
        text_cols = ['company_name', 'contact_name', 'contact_title', 
                    'address', 'city', 'region', 'country', 'postal_code']
        
        for col in text_cols:
            if col in df_clean.columns:
                # Supprimer les espaces
                df_clean[col] = df_clean[col].str.strip()
                # Standardiser la casse
                df_clean[col] = df_clean[col].str.title()
                # Remplacer les valeurs nulles par 'Inconnu'
                null_count = df_clean[col].isnull().sum()
                if null_count > 0:
                    df_clean[col] = df_clean[col].fillna('Inconnu')
                    changes_log.append(f"✓ {col} : {null_count} valeurs nulles → 'Inconnu'")
        
        # 3. Standardiser les pays
        if 'country' in df_clean.columns:
            # Mapper les variations
            country_mapping = {
                'Usa': 'USA',
                'United States': 'USA',
                'U.S.A': 'USA',
                'U.K': 'UK',
                'United Kingdom': 'UK',
                'France': 'France',
                'Germany': 'Germany',
                # Ajoutez d'autres mappings selon vos données
            }
            
            df_clean['country'] = df_clean['country'].replace(country_mapping)
            unique_countries = df_clean['country'].nunique()
            changes_log.append(f"✓ Pays standardisés ({unique_countries} pays uniques)")
        
        # 4. Gestion des téléphones/fax
        phone_cols = ['phone', 'fax']
        for col in phone_cols:
            if col in df_clean.columns:
                # Nettoyer les formats
                df_clean[col] = df_clean[col].str.replace(r'[^\d\+\(\)\s-]', '', regex=True)
        
        # 5. Créer des régions géographiques
        if 'country' in df_clean.columns:
            europe = ['France', 'Germany', 'UK', 'Italy', 'Spain', 'Switzerland']
            north_america = ['USA', 'Canada', 'Mexico']
            asia = ['Japan', 'China', 'Singapore']
            
            def assign_region(country):
                if country in europe:
                    return 'Europe'
                elif country in north_america:
                    return 'Amérique du Nord'
                elif country in asia:
                    return 'Asie'
                else:
                    return 'Autre'
            
            df_clean['region_geo'] = df_clean['country'].apply(assign_region)
            changes_log.append("✓ Régions géographiques créées")
        
        # 6. Vérifier les doublons
        if 'customer_id' in df_clean.columns:
            duplicates = df_clean.duplicated(subset=['customer_id']).sum()
            if duplicates > 0:
                df_clean = df_clean.drop_duplicates(subset=['customer_id'])
                changes_log.append(f"✓ {duplicates} doublons sur customer_id supprimés")
        
        print(f"   ✓ {len(changes_log)} transformations appliquées")
        for log in changes_log:
            print(f"      {log}")
        
        return df_clean