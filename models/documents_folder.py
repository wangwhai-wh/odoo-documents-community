# -*- coding: utf-8 -*-
# Part of Odoo Community Extension. See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class DocumentsFolder(models.Model):
    _name = 'documents.folder'
    _description = 'Document Folder'
    _parent_store = True
    _order = 'sequence, complete_name, id'

    name = fields.Char(string='Folder Name', required=True, index=True)
    complete_name = fields.Char(
        string='Full Path', compute='_compute_complete_name', recursive=True, store=True)
    parent_id = fields.Many2one(
        'documents.folder', string='Parent Folder', index=True, ondelete='cascade')
    parent_path = fields.Char(index=True)
    child_ids = fields.One2many('documents.folder', 'parent_id', string='Subfolders')
    sequence = fields.Integer(string='Sequence', default=10)
    description = fields.Text(string='Description')
    document_ids = fields.One2many('documents.document', 'folder_id', string='Documents')
    document_count = fields.Integer(
        string='Documents Count', compute='_compute_document_count')
    total_document_count = fields.Integer(
        string='Documents (incl. subfolders)', compute='_compute_total_document_count',
        help='Number of documents stored in this folder and in all its subfolders. '
             'A parent folder holding only subfolders used to report 0 documents.')
    company_id = fields.Many2one(
        'res.company', string='Company', required=True, index=True,
        default=lambda self: self.env.company)
    active = fields.Boolean(string='Active', default=True)

    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for folder in self:
            if folder.parent_id:
                folder.complete_name = '%s / %s' % (folder.parent_id.complete_name, folder.name)
            else:
                folder.complete_name = folder.name

    @api.depends('document_ids')
    def _compute_document_count(self):
        for folder in self:
            folder.document_count = len(folder.document_ids)

    @api.depends('document_ids', 'child_ids')
    def _compute_total_document_count(self):
        Folder = self.env['documents.folder']
        for folder in self:
            if folder.id:
                subtree = Folder.search([('parent_path', '=like', folder.parent_path + '%')])
            else:
                subtree = folder
            folder.total_document_count = self.env['documents.document'].search_count([
                ('folder_id', 'in', subtree.ids),
            ]) if subtree else 0

    @api.constrains('parent_id')
    def _check_parent_id(self):
        for folder in self:
            current = folder.parent_id
            seen = folder
            while current:
                if current == seen:
                    raise ValidationError(_('A folder cannot be set as its own parent or as the parent of one of its subfolders.'))
                current = current.parent_id

    @api.depends('name', 'complete_name')
    def _compute_display_name(self):
        for folder in self:
            folder.display_name = folder.complete_name or folder.name