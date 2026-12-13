# agro_transformation_loss (version corrigée 18.0.1.1.0)

Ajoute, sur l'ordre de fabrication, un onglet « Transformation et pertes » (toujours visible ; les valeurs se remplissent quand l'ordre est TERMINÉ).
Tout est calculé : aucune saisie, aucun changement de coût produit, aucun rebut créé.

## Installation / mise à jour (Windows)
1. Copier le dossier `agro_transformation_loss` dans `C:\odoo_custom` (dossier présent dans `addons_path`).
2. Arrêter le service Odoo, puis lancer (adapter les chemins) :
   python.exe odoo-bin -c odoo.conf -d <base_test> -u agro_transformation_loss
3. Relancer le service. Prérequis : modules mrp et stock_account, valorisation automatisée sur la catégorie.

## Test manuel (poisson)
Nomenclature : 5 kg de filet pour 10 kg de poisson entier ; sous-produits parures 1,5 kg (15 %) et déchets 3,5 kg (0 %).
Poisson entier : 10 kg à 60 DH/kg. Ordre : consommé 10 kg ; produit 4,6 kg de filet ; parures 1,4 kg ; terminer.
Résultats attendus dans l'onglet :
- Poids brut 10 ; poids après 4,6 ; sous-produits 1,4
- Perte 5,4 kg ; perte nette 4,0 kg ; taux de perte 54 % ; taux théorique 50 % ; écart +4 points
- Coût initial 600 ; coût par kg avant 60 ; ramené au poids utile 130,43 ; après transformation 110,87

## Avant la mise à jour : nettoyage de l'ancienne version
- Supprimer les rebuts en brouillon créés par l'ancienne version (Inventaire > Opérations > Rebut, état Brouillon, origine « Perte Transformation OF »).
- Contrôler le champ Coût des produits fabriqués : l'ancienne version l'écrasait à chaque ordre terminé.
