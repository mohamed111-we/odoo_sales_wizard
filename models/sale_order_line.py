# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def action_open_wizard(self):
        self.ensure_one()
        return {
            'name': _('Order Lines Details Wizard'),
            'type': 'ir.actions.act_window',
            'res_model': 'order.lines.details.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('sale_custom_action.order_lines_details_wizard_form').id,
            'target': 'new',
        }