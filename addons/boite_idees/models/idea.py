from odoo import models, fields, api

class Attestation(models.Model):
    _name = "attestation"
    _description = "Gestion des Attestations Générées"
    _order = "generation_date desc, id desc"

    name = fields.Char(string="Référence", readonly=True, default=lambda self: 'New')
    employee_id = fields.Many2one('res.users', string="Employé", required=True, default=lambda self: self.env.user)
    generation_date = fields.Datetime(string="Date de génération", required=True, default=fields.Datetime.now)
    
    # Type d'attestation
    attestation_type = fields.Selection([
        ('work', 'Attestation de Travail'),
        ('salary', 'Attestation de Salaire'),
        ('employment', 'Attestation d\'Emploi'),
        ('residence', 'Attestation de Résidence'),
        ('certificate', 'Certificat'),
        ('other', 'Autre')
    ], string="Type d'attestation", required=True, default='work')
    
    # Contenu de l'attestation
    content = fields.Html(string="Contenu de l'attestation", required=True, help="Contenu de l'attestation à générer")
    template_name = fields.Char(string="Modèle utilisé", help="Nom du modèle d'attestation utilisé")
    
    # Informations supplémentaires
    purpose = fields.Text(string="Objet/Motif", help="Objet ou motif de la demande d'attestation")
    language = fields.Selection([
        ('fr_FR', 'Français'),
        ('en_US', 'English'),
        ('ar_MA', 'العربية')
    ], string="Langue", default='fr_FR', required=True)
    
    # Workflow de génération et validation
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('generated', 'Générée'),
        ('validated', 'Validée'),
        ('sent', 'Envoyée')
    ], string="Statut", default='draft', required=True)
    
    # Fichier généré
    pdf_file = fields.Binary(string="Fichier PDF", readonly=True, attachment=True)
    pdf_filename = fields.Char(string="Nom du fichier PDF", readonly=True)
    pdf_generation_date = fields.Datetime(string="Date de génération PDF", readonly=True)
    
    # Validation
    validator_id = fields.Many2one('res.users', string="Validateur", compute="_compute_validator", store=True)
    validation_date = fields.Datetime(string="Date de validation", readonly=True)
    validated_by = fields.Many2one('res.users', string="Validé par", readonly=True)
    validator_comment = fields.Text(string="Commentaire du validateur")
    
    # Envoi
    sent_date = fields.Datetime(string="Date d'envoi", readonly=True)
    sent_to = fields.Char(string="Envoyé à", help="Email ou destinataire")
    sent_by = fields.Many2one('res.users', string="Envoyé par", readonly=True)
    
    @api.depends('employee_id')
    def _compute_validator(self):
        for record in self:
            # Chercher un utilisateur admin par défaut pour valider
            if record.employee_id:
                try:
                    admin_user = self.env['res.users'].search([('groups_id', 'in', self.env.ref('base.group_system').ids)], limit=1)
                    record.validator_id = admin_user if admin_user else False
                except:
                    record.validator_id = False
            else:
                record.validator_id = False
    
    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('attestation') or 'New'
        return super(Attestation, self).create(vals)
    
    def action_generate(self):
        """Génère l'attestation"""
        self.write({
            'state': 'generated',
            'generation_date': fields.Datetime.now()
        })
        # Ici on pourrait générer le PDF
        # self._generate_pdf()
    
    def action_validate(self):
        """Valide l'attestation"""
        self.write({
            'state': 'validated',
            'validation_date': fields.Datetime.now(),
            'validated_by': self.env.user.id
        })
    
    def action_send(self):
        """Marque l'attestation comme envoyée"""
        self.write({
            'state': 'sent',
            'sent_date': fields.Datetime.now(),
            'sent_by': self.env.user.id
        })
    
    def action_reset_to_draft(self):
        """Remet l'attestation en brouillon"""
        self.write({'state': 'draft'})
    
    def action_download_pdf(self):
        """Télécharge le PDF de l'attestation"""
        # Cette méthode pourrait générer et retourner le PDF
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/attestation/%s/pdf_file/%s' % (self.id, self.pdf_filename or 'attestation.pdf'),
            'target': 'self',
        }