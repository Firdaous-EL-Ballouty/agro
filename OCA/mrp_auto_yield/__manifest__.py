{
    'name': 'MRP - Rendement automatique',
    'version': '18.0.1.1.1',
    'category': 'Manufacturing',
    'summary': "Estime automatiquement la quantité à consommer à partir du rendement historique",
    'description': """
Estimation automatique de la quantité à consommer
=================================================
Quantité à consommer = Quantité à produire / Rendement estimé

Le rendement estimé est calculé à partir des OF terminés (moyenne pondérée) :
1. par fournisseur de la matière (si assez d'historique),
2. sinon sur l'ensemble des OF de la nomenclature,
3. sinon valeur par défaut de la nomenclature.
""",
    'depends': ['mrp'],
    'data': [
        'views/mrp_bom_views.xml',
        'views/mrp_production_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
