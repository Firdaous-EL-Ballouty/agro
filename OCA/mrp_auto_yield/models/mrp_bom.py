import statistics

from odoo import fields, models

MIN_HISTORY = 3        # nb minimum d'OF pour utiliser un historique d'estimation
MIN_HALF_WIDTH = 5.0   # demi-largeur minimale (points de %) autour de la médiane


class MrpBom(models.Model):
    _inherit = 'mrp.bom'

    # --- Paramètres ---
    x_auto_yield = fields.Boolean("Rendement automatique")
    x_driver_line_id = fields.Many2one(
        'mrp.bom.line', string="Composant concerné",
        help="Ligne de la nomenclature dont la quantité est estimée "
             "(ex. viande entière).")
    x_default_yield = fields.Float(
        "Rendement par défaut (%)", default=80.0,
        help="Utilisé quand il n'y a pas assez d'historique.")
    x_history_count = fields.Integer(
        "Nb d'OF utilisés pour l'estimation", default=10)
    x_bounds_mode = fields.Selection(
        [('manual', "Manuel"), ('auto', "Automatique (historique)")],
        string="Bornes min/max", default='manual', required=True,
        help="Automatique : bornes calculées par la méthode IQR sur "
             "l'historique, dès que le nombre d'OF minimum est atteint. "
             "Sinon les valeurs manuelles ci-dessous sont utilisées.")
    x_auto_min_orders = fields.Integer(
        "Nb d'OF minimum (mode automatique)", default=20)
    x_yield_min = fields.Float("Rendement min manuel (%)", default=50.0)
    x_yield_max = fields.Float("Rendement max manuel (%)", default=100.0)

    # --- Historique ---
    def _x_history_mos(self):
        """OF terminés exploitables (rendement physiquement possible)."""
        self.ensure_one()
        return self.env['mrp.production'].search([
            ('bom_id', '=', self.id),
            ('state', '=', 'done'),
            ('x_qty_consommee', '>', 0),
            ('x_rendement_reel', '>', 0),
            ('x_rendement_reel', '<=', 100),
        ], order='date_finished desc', limit=200)

    def _x_get_bounds(self):
        """Retourne (min, max, source) en %."""
        self.ensure_one()
        mn, mx, source = self.x_yield_min, self.x_yield_max, 'manuel'
        if self.x_bounds_mode == 'auto':
            ys = self._x_history_mos().mapped('x_rendement_reel')
            if len(ys) >= max(self.x_auto_min_orders, 4):
                q1, med, q3 = statistics.quantiles(ys, n=4)
                iqr = q3 - q1
                mn = min(q1 - 1.5 * iqr, med - MIN_HALF_WIDTH)
                mx = max(q3 + 1.5 * iqr, med + MIN_HALF_WIDTH)
                mn, mx = max(mn, 0.0), min(mx, 100.0)
                source = 'automatique (IQR, %d OF)' % len(ys)
            else:
                source = 'manuel (historique insuffisant : %d OF)' % len(ys)
        return mn, mx, source

    # --- Estimation ---
    def _x_estimate_yield(self, partner=None):
        """Retourne le rendement estimé, entre 0 et 1 (ex. 0.80)."""
        self.ensure_one()
        MO = self.env['mrp.production']
        mn, mx, _source = self._x_get_bounds()
        base = [
            ('bom_id', '=', self.id),
            ('state', '=', 'done'),
            ('x_rendement_reel', '>=', mn),
            ('x_rendement_reel', '<=', mx),
        ]

        def weighted(domain):
            mos = MO.search(domain, order='date_finished desc',
                            limit=self.x_history_count)
            produced = sum(mos.mapped('x_qty_produite'))
            consumed = sum(mos.mapped('x_qty_consommee'))
            return (produced / consumed, len(mos)) if consumed else (0.0, 0)

        if partner:
            y, n = weighted(base + [('x_fournisseur_id', '=', partner.id)])
            if n >= MIN_HISTORY and y:
                return y
        y, n = weighted(base)
        if n >= MIN_HISTORY and y:
            return y
        return (self.x_default_yield or 100.0) / 100.0
