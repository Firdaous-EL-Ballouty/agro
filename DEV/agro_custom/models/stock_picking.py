from odoo import _, api, fields, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    x_invoice_id = fields.Many2one(
        'account.move', string='Facture', copy=False, readonly=True)
    x_total_amount = fields.Float(
        string='Montant HT', compute='_compute_x_total_amount',
        digits='Product Price')

    @api.depends('move_ids.sale_line_id.price_unit', 'move_ids.quantity',
                 'move_ids.product_uom_qty', 'move_ids.state')
    def _compute_x_total_amount(self):
        for picking in self:
            picking.x_total_amount = sum(
                move.x_sale_amount for move in picking.move_ids
                if move.state != 'cancel')

    def action_x_invoice_pickings(self):
        """Cree une facture brouillon par client a partir des BL selectionnes."""
        pickings = self.filtered(
            lambda p: p.state == 'done'
            and p.picking_type_code == 'outgoing'
            and p.sale_id
            and not p.x_invoice_id)
        if not pickings:
            raise UserError(_(
                'Aucun BL livre et non facture dans la selection.'))

        invoices = self.env['account.move']
        partners = pickings.mapped('partner_id.commercial_partner_id')
        for partner in partners:
            picks = pickings.filtered(
                lambda p: p.partner_id.commercial_partner_id == partner)
            lines = []
            for move in picks.mapped('move_ids'):
                sale_line = move.sale_line_id
                if not sale_line or move.state != 'done' or not move.quantity:
                    continue
                line_vals = {
                    'product_id': move.product_id.id,
                    'name': '%s - %s' % (sale_line.name, move.picking_id.name),
                    'quantity': move.quantity,
                    'product_uom_id': move.product_uom.id,
                    'price_unit': sale_line.price_unit,
                    'tax_ids': [(6, 0, sale_line.tax_id.ids)],
                    'sale_line_ids': [(6, 0, sale_line.ids)],
                }
                # Report du cout (module marge sur factures) : cout de la ligne
                # de commande, sinon cout actuel du produit.
                if ('purchase_price' in self.env['account.move.line']._fields
                        and 'purchase_price' in sale_line._fields):
                    line_vals['purchase_price'] = (
                        sale_line.purchase_price
                        or move.product_id.standard_price)
                lines.append((0, 0, line_vals))
            if not lines:
                continue
            first_order = picks[0].sale_id
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': partner.id,
                'currency_id': first_order.currency_id.id,
                'invoice_payment_term_id': first_order.payment_term_id.id,
                'invoice_origin': ', '.join(picks.mapped('name')),
                'invoice_line_ids': lines,
            })
            picks.write({'x_invoice_id': invoice.id})
            invoices |= invoice

        if not invoices:
            raise UserError(_('Aucune ligne a facturer dans la selection.'))
        action = self.env['ir.actions.act_window']._for_xml_id(
            'account.action_move_out_invoice_type')
        action['domain'] = [('id', 'in', invoices.ids)]
        return action
