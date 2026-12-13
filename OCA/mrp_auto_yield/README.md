# mrp_auto_yield (Odoo 18)

Quantité à consommer = Quantité à produire / Rendement estimé

## Installation
1. Copier le dossier `mrp_auto_yield` dans votre dossier addons.
2. Redémarrer Odoo, activer le mode développeur, Applications > Mettre à jour la liste.
3. Installer « MRP - Rendement automatique ».

## Configuration
Nomenclature > onglet « Rendement automatique » :
- cocher « Rendement automatique »,
- choisir le composant concerné (ex. viande entière),
- régler rendement par défaut, nb d'OF d'historique, bornes min/max.
Activer aussi « Consommation flexible » (onglet Divers) pour que l'opérateur
puisse ajuster le réel : il alimentera l'historique.

## Utilisation
Créer l'OF, choisir le fournisseur : la quantité se recalcule seule. Le bouton « Recalculer l'estimation » force un recalcul.
Ordre de l'estimation : fournisseur (>= 3 OF) > global nomenclature (>= 3 OF) > défaut.

## Notes
- Cible Odoo 18 (compatible 17) (move.quantity). Pour Odoo 16, remplacer `quantity` par `quantity_done`
  et adapter la syntaxe `invisible`/`required` des vues (domaines au lieu d'expressions Python).
- Le rendement réel n'est calculé que sur la ligne « composant concerné ».

## Mode automatique des bornes (v18.0.1.1.0)
Nomenclature > Rendement automatique > « Bornes min/max » = Automatique.
Dès que le nb d'OF minimum est atteint (20 par défaut), les bornes sont calculées
par la méthode IQR (Q1 - 1,5 IQR ; Q3 + 1,5 IQR) sur les 200 derniers OF terminés,
plafonnées à [0 ; 100] et élargies d'au moins 5 points autour de la médiane.
Avant ce seuil, les bornes manuelles s'appliquent.
