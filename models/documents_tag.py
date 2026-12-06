# -*- coding: utf-8 -*-
# Part of Odoo Community Extension. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class DocumentsTag(models.Model):
    _name = 'documents.tag'
    _description = 'Document Tag'
    _order = 'sequence, name'

    name = fields.Char(string='Tag Name', required=True, index=True)
    sequence = fields.Integer(string='Sequence', default=10)
    color = fields.Integer(string='Color Index')
    description = fields.Char(string='Description')
    document_ids = fields.Many2many(
        'documents.document', 'documents_document_tag_rel', 'tag_id', 'document_id',
        string='Documents')