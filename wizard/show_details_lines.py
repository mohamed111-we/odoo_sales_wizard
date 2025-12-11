from odoo import models, fields, api


class OrderLinesDetailsWizard(models.TransientModel):
    _name = "order.lines.details.wizard"
    _description = "Order Lines Details Wizard"

    line_ids = fields.One2many(
        'order.lines.details.wizard.line',
        'wizard_id',
        string='Lines'
    )
    name = fields.Char()
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer'
    )
    date_order = fields.Datetime(
        'Order Date'
    )
    payment_term_id = fields.Many2one(
        comodel_name='account.payment.term',
        string="Payment Terms"
    )
    amount_untaxed = fields.Monetary(
        string="Untaxed Amount",
        currency_field='currency_id',
        tracking=5
    )
    amount_total = fields.Monetary(
        string="Total",
        currency_field='currency_id',
        tracking=4
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )

    @api.model
    def default_get(self, fields):
        res = super().default_get(fields)
        # print('res========', res)
        context = self.env.context
        if context.get('active_model') == 'sale.order.line' and context.get('active_id'):
            line = self.env['sale.order.line'].browse(context['active_id'])
            # print('line=================', line)
            # Fields In form
            res['name'] = line.order_id.name
            res['partner_id'] = line.order_id.partner_id.id
            res['date_order'] = line.order_id.date_order
            res['payment_term_id'] = line.order_id.payment_term_id.id
            res['amount_untaxed'] = line.order_id.amount_untaxed
            res['amount_total'] = line.order_id.amount_total
            res['line_ids'] = [(0, 0, {
                'product_template_id': line.product_template_id.id,
                'product_uom_qty': line.product_uom_qty,
                'price_unit': line.price_unit,
                'price_subtotal': line.price_subtotal,
                'currency_id': line.order_id.currency_id.id,
                'tax_ids': [(6, 0, line.tax_ids.ids)],
            })]
        return res

    def action_create_invoice(self):
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.today(),
            'currency_id': self.currency_id.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': line.product_template_id.id,
                'quantity': line.product_uom_qty,
                'price_unit': line.price_unit,
                'tax_ids': [(6, 0, line.tax_ids.ids)],
                'price_subtotal' : line.price_subtotal
            }) for line in self.line_ids],
        })
        invoice.action_post()
        self.env['account.payment.register'].with_context(active_model='account.move', active_ids=invoice.ids).create({
            'payment_date': invoice.date,
        })._create_payments()
        return {
            'name': 'Open Invoice',
            'view_mode': 'form',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'type': 'ir.actions.act_window',
            'context': {}
        }


class OrderLinesDetailsWizardLine(models.TransientModel):
    _name = "order.lines.details.wizard.line"
    _description = "Order Lines Details Wizard Line"

    wizard_id = fields.Many2one(
        'order.lines.details.wizard'
    )
    product_template_id = fields.Many2one(
        string="Product",
        comodel_name='product.template',
    )
    product_uom_qty = fields.Float(
        string="Quantity",
        digits='Product Unit',
        default=1.0
    )
    price_unit = fields.Float(
        string="Unit Price"
    )
    price_subtotal = fields.Monetary(
        string="Subtotal",
        currency_field='currency_id'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )
    tax_ids = fields.Many2many(
        comodel_name='account.tax',
        string="Taxes",
    )
