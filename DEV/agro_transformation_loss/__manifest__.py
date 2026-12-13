# -*- coding: utf-8 -*-
{
    'name': 'Agroalimentaire - Pertes et coûts utiles',
    'version': '18.0.1.1.0',
    'category': 'Manufacturing/Manufacturing',
    'summary': 'Poids, pertes, rendement et coûts avant/après transformation, '
               'calculés automatiquement depuis l\'ordre de fabrication',
    'description': """
Ce module n'ajoute AUCUNE saisie : tout est calculé à partir des mouvements
de stock de l'ordre de fabrication terminé (quantités consommées, produites,
sous-produits et couches de valorisation).
Il ne modifie pas le coût des produits et ne crée aucun rebut.
    """,
    'author': 'Custom Dev',
    'license': 'LGPL-3',
    'depends': ['mrp', 'stock_account'],
    'data': [
        'views/mrp_production_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
