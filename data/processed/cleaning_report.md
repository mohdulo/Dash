# 📋 Rapport de Nettoyage des Données

**Date de génération** : 2026-01-21 10:57:56

## 📈 Résumé Global

| Table | Lignes avant | Lignes après | Colonnes | Réduction nuls |
|-------|-------------|--------------|----------|----------------|
| customers | 91 | 91 | 12 | 60 |
| orders | 830 | 830 | 14 | 0 |
| order_details | 2,155 | 2,155 | 5 | 0 |
| products | 77 | 77 | 10 | 0 |

**Total des valeurs nulles supprimées** : 60

## 📊 Détails par Table

### 🗂️ CUSTOMERS

- **Lignes** : 91 → 91 (0.0% de changement)
- **Valeurs nulles** : 83 → 23
- **Doublons supprimés** : 0
- **Mémoire** : 0.06 MB → 0.06 MB

**Colonnes après nettoyage** :

- `customerid` : object | 91 valeurs uniques | 0 nulls
- `companyname` : object | 91 valeurs uniques | 0 nulls
- `contactname` : object | 91 valeurs uniques | 0 nulls
- `contacttitle` : object | 12 valeurs uniques | 0 nulls
- `address` : object | 91 valeurs uniques | 0 nulls
- `city` : object | 70 valeurs uniques | 0 nulls
- `region` : object | 19 valeurs uniques | 0 nulls
- `postalcode` : object | 86 valeurs uniques | 1 nulls
- `country` : object | 21 valeurs uniques | 0 nulls
- `phone` : object | 91 valeurs uniques | 0 nulls
- `fax` : object | 69 valeurs uniques | 22 nulls
- `region_geo` : object | 3 valeurs uniques | 0 nulls

--------------------------------------------------

### 🗂️ ORDERS

- **Lignes** : 830 → 830 (0.0% de changement)
- **Valeurs nulles** : 547 → 547
- **Doublons supprimés** : 0
- **Mémoire** : 0.52 MB → 0.37 MB

**Colonnes après nettoyage** :

- `orderid` : int64 | 830 valeurs uniques | 0 nulls
- `customerid` : object | 89 valeurs uniques | 0 nulls
- `employeeid` : int64 | 9 valeurs uniques | 0 nulls
- `orderdate` : datetime64[ns] | 480 valeurs uniques | 0 nulls
- `requireddate` : datetime64[ns] | 454 valeurs uniques | 0 nulls
- `shippeddate` : datetime64[ns] | 387 valeurs uniques | 21 nulls
- `shipvia` : int64 | 3 valeurs uniques | 0 nulls
- `freight` : float64 | 791 valeurs uniques | 0 nulls
- `shipname` : object | 90 valeurs uniques | 0 nulls
- `shipaddress` : object | 89 valeurs uniques | 0 nulls
- `shipcity` : object | 70 valeurs uniques | 0 nulls
- `shipregion` : object | 19 valeurs uniques | 507 nulls
- `shippostalcode` : object | 84 valeurs uniques | 19 nulls
- `shipcountry` : object | 21 valeurs uniques | 0 nulls

--------------------------------------------------

### 🗂️ ORDER_DETAILS

- **Lignes** : 2,155 → 2,155 (0.0% de changement)
- **Valeurs nulles** : 0 → 0
- **Doublons supprimés** : 0
- **Mémoire** : 0.08 MB → 0.08 MB

**Colonnes après nettoyage** :

- `orderid` : int64 | 830 valeurs uniques | 0 nulls
- `productid` : int64 | 77 valeurs uniques | 0 nulls
- `unitprice` : float64 | 116 valeurs uniques | 0 nulls
- `quantity` : int64 | 55 valeurs uniques | 0 nulls
- `discount` : float64 | 11 valeurs uniques | 0 nulls

--------------------------------------------------

### 🗂️ PRODUCTS

- **Lignes** : 77 → 77 (0.0% de changement)
- **Valeurs nulles** : 0 → 0
- **Doublons supprimés** : 0
- **Mémoire** : 0.01 MB → 0.01 MB

**Colonnes après nettoyage** :

- `productid` : int64 | 77 valeurs uniques | 0 nulls
- `productname` : object | 77 valeurs uniques | 0 nulls
- `supplierid` : int64 | 29 valeurs uniques | 0 nulls
- `categoryid` : int64 | 8 valeurs uniques | 0 nulls
- `quantityperunit` : object | 70 valeurs uniques | 0 nulls
- `unitprice` : float64 | 62 valeurs uniques | 0 nulls
- `unitsinstock` : int64 | 51 valeurs uniques | 0 nulls
- `unitsonorder` : int64 | 10 valeurs uniques | 0 nulls
- `reorderlevel` : int64 | 7 valeurs uniques | 0 nulls
- `discontinued` : int64 | 2 valeurs uniques | 0 nulls

--------------------------------------------------

## ⚠️  Problèmes Identifiés

✅ Aucun problème majeur identifié.

## 🎯 Recommendations

1. **Vérifier les relations** entre tables avant jointure
2. **Valider les clés étrangères** entre order_details, orders, products et customers
3. **Créer des index** sur les colonnes fréquemment utilisées pour les jointures
4. **Considérer la normalisation** si nécessaire pour les analyses spécifiques
