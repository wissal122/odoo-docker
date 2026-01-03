from odoo import api, fields, models


class Visitor(models.Model):
    _name = 'enregistrement.visiteur'
    _description = 'Visiteur'
    _rec_name = 'name'

    name = fields.Char(string='Reference', required=True, default='/')
    first_name = fields.Char(string='Prénom')
    last_name = fields.Char(string='Nom')
    email = fields.Char(string='Email')
    phone = fields.Char(string='Téléphone')
    document_id = fields.Char(string='Pièce d\'identité')
    company_id = fields.Many2one('res.company', string='Société', default=lambda self: self.env.company)
    host_id = fields.Many2one('res.partner', string='Hôte')
    vehicle = fields.Char(string='Véhicule')
    note = fields.Text(string='Remarques')
    check_in = fields.Datetime(string='Heure d\'arrivée', default=fields.Datetime.now)
    check_out = fields.Datetime(string='Heure de départ')
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('checked_in', 'Enregistré'),
        ('checked_out', 'Parti'),
    ], string='Statut', default='draft')

    @api.model
    def create(self, vals):
        if vals.get('name', '/') in (False, '/', None):
            vals['name'] = self.env['ir.sequence'].next_by_code('enregistrement.visiteur') or '/'
        return super(Visitor, self).create(vals)

    def action_check_in(self):
        for rec in self:
            rec.state = 'checked_in'
            rec.check_in = fields.Datetime.now()

    def action_check_out(self):
        for rec in self:
            rec.state = 'checked_out'
            rec.check_out = fields.Datetime.now()
