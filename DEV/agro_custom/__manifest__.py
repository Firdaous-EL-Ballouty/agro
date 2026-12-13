{
    'name': 'Agro - BL valorise et facturation depuis BL',
    'version': '18.0.1.0.0',
    'summary': 'Montant sur les BL (liste et formulaire) et facturation depuis les BL',
    'depends': ['sale_stock', 'account'],
    'data': [
        'views/stock_picking_views.xml',
        'data/server_actions.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
