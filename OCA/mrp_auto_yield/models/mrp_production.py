from odoo import api, fields, models


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    x_fournisseur_id = fields.Many2one(
        'res.partner', string="Fournisseur matière")
    x_rendement_estime = fields.Float(
        "Rendement estimé (%)", compute='_compute_x_rendement_estime',
        store=True, readonly=False)
    x_qty_produite = fields.Float(compute='_compute_x_yield', store=True)
    x_qty_consommee = fields.Float(compute='_compute_x_yield', store=True)
    x_rendement_reel = fields.Float(
        "Rendement réel (%)", compute='_compute_x_yield', store=True)

    @api.depends('bom_id', 'x_fournisseur_id')
    def _compute_x_rendement_estime(self):
        for mo in self:
            bom = mo.bom_id
            if bom and bom.x_auto_yield:
                mo.x_rendement_estime = bom._x_estimate_yield(
                    mo.x_fournisseur_id) * 100
            else:
                mo.x_rendement_estime = 0.0

    @api.depends('state', 'qty_produced', 'move_raw_ids.quantity',
                 'bom_id.x_driver_line_id')
    def _compute_x_yield(self):
        for mo in self:
            line = mo.bom_id.x_driver_line_id
            moves = mo.move_raw_ids.filtered(
                lambda m: line and m.bom_line_id == line)
            consumed = sum(moves.mapped('quantity'))
            mo.x_qty_consommee = consumed
            mo.x_qty_produite = mo.qty_produced
            mo.x_rendement_reel = (
                mo.qty_produced / consumed * 100 if consumed else 0.0)

    def _get_move_raw_values(self, *args, **kwargs):
        vals = super()._get_move_raw_values(*args, **kwargs)
        bom = self.bom_id
        if bom.x_auto_yield and bom.x_driver_line_id \
                and vals.get('bom_line_id') == bom.x_driver_line_id.id:
            y = bom._x_estimate_yield(self.x_fournisseur_id)
            if y:
                vals['product_uom_qty'] = self.product_qty / y
        return vals

    def _x_apply_estimate(self):
        """Applique le rendement estimé à la ligne du composant concerné."""
        for mo in self.filtered(lambda m: m.state in ('draft', 'confirmed')):
            bom = mo.bom_id
            if not bom.x_auto_yield or not bom.x_driver_line_id:
                continue
            y = bom._x_estimate_yield(mo.x_fournisseur_id)
            move = mo.move_raw_ids.filtered(
                lambda m: m.bom_line_id == bom.x_driver_line_id)[:1]
            if move and y:
                move.product_uom_qty = mo.product_qty / y
                mo.x_rendement_estime = y * 100

    @api.onchange('x_fournisseur_id')
    def _onchange_x_fournisseur_id(self):
        """Recalcul automatique quand on change le fournisseur."""
        self._x_apply_estimate()

    def action_recalculate_estimate(self):
        """Bouton : force le recalcul (ex. après nouveaux OF terminés)."""
        self._x_apply_estimate()
        return True
