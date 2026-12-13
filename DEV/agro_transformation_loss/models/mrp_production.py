# -*- coding: utf-8 -*-
from odoo import api, fields, models


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    # ------------------------------------------------------------------
    # Poids (en kg) : calculés depuis les mouvements de stock de l'ordre
    # ------------------------------------------------------------------
    poids_brut_reel = fields.Float(
        string="Poids brut réel (kg)",
        compute='_compute_agro_transformation', store=True, digits=(16, 3),
        help="Quantité réellement consommée de matière première (mouvements "
             "de consommation terminés de l'ordre).")
    poids_apres_transformation = fields.Float(
        string="Poids après transformation (kg)",
        compute='_compute_agro_transformation', store=True, digits=(16, 3),
        help="Quantité réellement obtenue du produit principal.")
    poids_sous_produits = fields.Float(
        string="Poids des sous-produits (kg)",
        compute='_compute_agro_transformation', store=True, digits=(16, 3),
        help="Quantité réellement obtenue en sous-produits (parures, etc.).")

    # ------------------------------------------------------------------
    # Pertes et rendement
    # ------------------------------------------------------------------
    perte_kg = fields.Float(
        string="Perte (kg)",
        compute='_compute_agro_transformation', store=True, digits=(16, 3),
        help="Poids brut moins poids du produit principal.")
    perte_nette_kg = fields.Float(
        string="Perte nette (kg)",
        compute='_compute_agro_transformation', store=True, digits=(16, 3),
        help="Poids brut moins produit principal moins sous-produits : "
             "ce qui est réellement perdu (déchets).")
    taux_perte = fields.Float(
        string="Taux de perte",
        compute='_compute_agro_transformation', store=True, digits=(16, 4),
        help="Perte divisée par le poids brut (0,20 = 20 %).")
    taux_perte_theorique = fields.Float(
        string="Taux de perte théorique",
        compute='_compute_agro_transformation', store=True, digits=(16, 4),
        help="Taux de perte prévu par la nomenclature "
             "(1 moins la quantité produite divisée par les composants).")
    ecart_taux_perte = fields.Float(
        string="Écart de perte (points)",
        compute='_compute_agro_transformation', store=True, digits=(16, 4),
        help="Taux de perte réel moins taux théorique. Positif = plus de "
             "perte que prévu.")

    # ------------------------------------------------------------------
    # Coûts : lus dans la valorisation du stock (aucune saisie, aucune
    # modification du coût des produits)
    # ------------------------------------------------------------------
    company_currency_id = fields.Many2one(
        'res.currency', related='company_id.currency_id', readonly=True)
    cout_initial_brut = fields.Monetary(
        string="Coût d'achat initial (total)",
        compute='_compute_agro_transformation', store=True,
        currency_field='company_currency_id',
        help="Valeur de la matière consommée (couches de valorisation).")
    cout_unitaire_avant = fields.Monetary(
        string="Coût par kg avant transformation",
        compute='_compute_agro_transformation', store=True,
        currency_field='company_currency_id',
        help="Valeur de la matière consommée divisée par le poids brut.")
    cout_unitaire_utile = fields.Monetary(
        string="Coût par kg ramené au poids utile",
        compute='_compute_agro_transformation', store=True,
        currency_field='company_currency_id',
        help="Valeur de la matière consommée divisée par le poids du produit "
             "principal (toute la perte portée par le produit principal).")
    cout_unitaire_apres = fields.Monetary(
        string="Coût par kg après transformation",
        compute='_compute_agro_transformation', store=True,
        currency_field='company_currency_id',
        help="Coût valorisé du produit principal par kg, après répartition "
             "du coût avec les sous-produits (part du coût de la nomenclature).")

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------
    @api.model
    def _agro_to_kg(self, uom, qty):
        """Convertit une quantité en kg. Les unités qui ne sont pas des poids
        (pièces, cartons...) sont ignorées."""
        kg = self.env.ref('uom.product_uom_kgm', raise_if_not_found=False)
        if not kg or not uom:
            return qty
        if uom.category_id != kg.category_id:
            return 0.0
        return uom._compute_quantity(qty, kg)

    @api.depends(
        'state', 'bom_id', 'bom_id.product_qty', 'bom_id.bom_line_ids.product_qty',
        'move_raw_ids.state', 'move_raw_ids.quantity',
        'move_raw_ids.stock_valuation_layer_ids.value',
        'move_finished_ids.state', 'move_finished_ids.quantity',
        'move_finished_ids.stock_valuation_layer_ids.value')
    def _compute_agro_transformation(self):
        for mo in self:
            brut = apres = sous = 0.0
            value_in = value_out = 0.0
            theo = 0.0

            if mo.state == 'done':
                raw = mo.move_raw_ids.filtered(lambda m: m.state == 'done')
                fin = mo.move_finished_ids.filtered(lambda m: m.state == 'done')
                main = fin.filtered(lambda m: not m.byproduct_id)
                by = fin.filtered(lambda m: m.byproduct_id)

                brut = sum(mo._agro_to_kg(m.product_uom, m.quantity) for m in raw)
                apres = sum(mo._agro_to_kg(m.product_uom, m.quantity) for m in main)
                sous = sum(mo._agro_to_kg(m.product_uom, m.quantity) for m in by)

                for move in raw:
                    layers = move.stock_valuation_layer_ids
                    if layers:
                        value_in += -sum(layers.mapped('value'))
                    else:
                        # Pas de valorisation automatique : coût fiche produit
                        value_in += move.product_id.standard_price * move.quantity
                value_out = sum(main.stock_valuation_layer_ids.mapped('value'))

                bom = mo.bom_id
                if bom and bom.product_qty:
                    comp_kg = sum(
                        mo._agro_to_kg(line.product_uom_id, line.product_qty)
                        for line in bom.bom_line_ids)
                    out_kg = mo._agro_to_kg(bom.product_uom_id, bom.product_qty)
                    if comp_kg:
                        theo = max(0.0, 1.0 - out_kg / comp_kg)

            perte = max(0.0, brut - apres)
            taux = (perte / brut) if brut else 0.0

            mo.poids_brut_reel = brut
            mo.poids_apres_transformation = apres
            mo.poids_sous_produits = sous
            mo.perte_kg = perte
            mo.perte_nette_kg = max(0.0, brut - apres - sous)
            mo.taux_perte = taux
            mo.taux_perte_theorique = theo
            mo.ecart_taux_perte = (taux - theo) if brut else 0.0
            mo.cout_initial_brut = value_in
            mo.cout_unitaire_avant = (value_in / brut) if brut else 0.0
            mo.cout_unitaire_utile = (value_in / apres) if apres else 0.0
            mo.cout_unitaire_apres = (value_out / apres) if apres else 0.0
