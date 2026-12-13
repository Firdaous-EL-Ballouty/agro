from odoo import api, fields, models


class StockMove(models.Model):
    _inherit = 'stock.move'

    x_sale_price_unit = fields.Float(
        string='Prix unitaire', compute='_compute_x_sale_values',
        digits='Product Price')
    x_sale_amount = fields.Float(
        string='Montant HT', compute='_compute_x_sale_values',
        digits='Product Price')
    x_unit_cost = fields.Float(
        string='Cout unitaire', compute='_compute_x_sale_values',
        digits='Product Price', groups='sales_team.group_sale_manager')

    @api.depends('sale_line_id.price_unit', 'quantity', 'product_uom_qty',
                 'state', 'product_id.standard_price')
    def _compute_x_sale_values(self):
        for move in self:
            price = move.sale_line_id.price_unit if move.sale_line_id else 0.0
            # BL termine : quantite livree. Sinon : quantite demandee (montant prevu).
            qty = move.quantity if move.state == 'done' else move.product_uom_qty
            move.x_sale_price_unit = price
            move.x_sale_amount = price * qty
            move.x_unit_cost = move.product_id.standard_price
