# -*- coding: utf-8 -*-
# Part of Odoo Community Extension. See LICENSE file for full copyright and licensing details.

import base64
import binascii
import html
import mimetypes

from odoo import _, api, fields, models
from odoo.exceptions import UserError

TEXT_EXTENSIONS = {
    '.txt', '.text', '.log', '.csv', '.tsv', '.md', '.markdown', '.rst',
    '.json', '.xml', '.yml', '.yaml', '.ini', '.conf', '.cfg', '.env',
    '.py', '.js', '.ts', '.css', '.scss', '.html', '.htm', '.sql', '.sh',
    '.bat', '.ps1', '.java', '.c', '.h', '.cpp', '.go', '.rb', '.php',
}
TEXT_MIMETYPES = {
    'application/json', 'application/xml', 'application/javascript',
    'application/x-yaml', 'application/x-sh', 'application/sql',
}
PREVIEW_TEXT_LIMIT = 200 * 1024          # bytes read for the inline text preview


class DocumentsDocument(models.Model):
    _name = 'documents.document'
    _description = 'Documents'
    _order = 'create_date desc, id desc'
    _check_company_auto = True

    name = fields.Char(string='Document Name', required=True, index=True)
    folder_id = fields.Many2one(
        'documents.folder', string='Folder', index=True, ondelete='restrict',
        check_company=True)
    tag_ids = fields.Many2many(
        'documents.tag', 'documents_document_tag_rel', 'document_id', 'tag_id',
        string='Tags')
    datas = fields.Binary(string='File', attachment=True, required=True)
    filename = fields.Char(string='File Name')
    file_size = fields.Float(
        string='Size (KB)', digits=(16, 2), compute='_compute_file_info', store=True)
    mimetype = fields.Char(
        string='MIME Type', compute='_compute_file_info', store=True)
    is_image = fields.Boolean(
        string='Is Image', compute='_compute_file_info', store=True)
    is_pdf = fields.Boolean(
        string='Is PDF', compute='_compute_file_info', store=True)
    description = fields.Text(string='Notes')
    owner_id = fields.Many2one(
        'res.users', string='Uploaded by', default=lambda self: self.env.user,
        check_company=True)
    partner_id = fields.Many2one(
        'res.partner', string='Contact', check_company=True)
    company_id = fields.Many2one(
        'res.company', string='Company', required=True, index=True,
        default=lambda self: self.env.company)
    active = fields.Boolean(string='Active', default=True)
    preview_type = fields.Selection(
        [('image', 'Image'), ('pdf', 'PDF'), ('text', 'Text'),
         ('video', 'Video'), ('audio', 'Audio'), ('other', 'Other')],
        string='Preview Type', compute='_compute_preview')
    preview_url = fields.Char(string='Preview URL', compute='_compute_preview')
    preview_html = fields.Html(
        string='Content', compute='_compute_preview', sanitize=False)

    @api.depends('datas', 'filename')
    def _compute_file_info(self):
        for document in self:
            content = document._raw_content()
            mimetype = mimetypes.guess_type(document.filename or '')[0]
            if not mimetype or mimetype == 'application/octet-stream':
                # Scanners and ERP exports often produce files without an extension,
                # guessing from the name alone then hides the preview entirely.
                mimetype = document._sniff_mimetype(content) or mimetype or 'application/octet-stream'
            document.file_size = round(len(content) / 1024.0, 2)
            document.mimetype = mimetype
            document.is_image = mimetype.startswith('image/')
            document.is_pdf = mimetype == 'application/pdf'

    @api.model
    def _sniff_mimetype(self, content):
        """Guess the type from the first bytes when the file name has no usable suffix."""
        head = (content or b'')[:2048]
        if head.startswith(b'%PDF'):
            return 'application/pdf'
        if head.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'image/png'
        if head.startswith(b'\xff\xd8\xff'):
            return 'image/jpeg'
        if head.startswith(b'GIF8'):
            return 'image/gif'
        if head.startswith(b'RIFF') and head[8:12] == b'WEBP':
            return 'image/webp'
        if head.startswith(b'PK\x03\x04'):
            return 'application/zip'
        if head and not any(byte < 9 or 13 < byte < 32 for byte in head[:512]):
            return 'text/plain'
        return ''

    @api.onchange('datas', 'filename')
    def _onchange_datas(self):
        for document in self:
            if document.datas and not document.name:
                document.name = (document.filename or '').rsplit('.', 1)[0]

    # ------------------------------------------------------------------
    # File access & preview
    # ------------------------------------------------------------------
    def _raw_content(self):
        """Return the stored file as plain bytes (empty when nothing stored)."""
        self.ensure_one()
        data = self.datas
        if not data:
            return b''
        if isinstance(data, (bytes, bytearray)):
            return bytes(data)
        if hasattr(data, 'read'):
            data.seek(0)
            return data.read()
        if isinstance(data, str):
            try:
                return base64.b64decode(data)
            except (binascii.Error, ValueError):
                return b''
        try:
            return bytes(data)
        except (TypeError, ValueError):
            return b''

    def _decode_text(self, content):
        """Decode a text file, falling back to the usual Chinese encodings."""
        for encoding in ('utf-8', 'gb18030', 'big5', 'latin-1'):
            try:
                return content.decode(encoding)
            except (UnicodeDecodeError, LookupError):
                continue
        return ''

    @api.depends('datas', 'filename', 'mimetype')
    def _compute_preview(self):
        for document in self:
            mimetype = document.mimetype or ''
            extension = ('.' + (document.filename or '').rsplit('.', 1)[-1].lower()
                         if '.' in (document.filename or '') else '')
            if mimetype.startswith('image/'):
                kind = 'image'
            elif mimetype == 'application/pdf':
                kind = 'pdf'
            elif mimetype.startswith('video/'):
                kind = 'video'
            elif mimetype.startswith('audio/'):
                kind = 'audio'
            elif (mimetype.startswith('text/') or mimetype in TEXT_MIMETYPES
                  or extension in TEXT_EXTENSIONS):
                kind = 'text'
            else:
                kind = 'other'

            url = '/documents/content/%s' % document.id
            document.preview_type = kind
            document.preview_url = url
            document.preview_html = document._preview_markup(kind, url)

    def _preview_markup(self, kind, url):
        """Build the inline preview block shown in the Content tab."""
        self.ensure_one()
        if not self.datas:
            return ''
        if kind == 'image':
            return ('<div style="text-align:center;padding:8px;">'
                    '<img src="%s" alt="%s" style="max-width:100%%;height:auto;'
                    'border:1px solid #e5e7eb;border-radius:8px;"/></div>'
                    % (url, html.escape(self.name or '')))
        if kind == 'pdf':
            return ('<iframe src="%s#view=FitH" title="%s" '
                    'style="width:100%%;height:78vh;min-height:640px;border:1px solid '
                    '#e5e7eb;border-radius:8px;background:#fff;"></iframe>'
                    % (url, html.escape(self.name or '')))
        if kind == 'video':
            return ('<div style="text-align:center;padding:8px;">'
                    '<video controls src="%s" style="max-width:100%%;max-height:70vh;'
                    'border-radius:8px;"></video></div>' % url)
        if kind == 'audio':
            return ('<div style="padding:16px;"><audio controls src="%s" '
                    'style="width:100%%;"></audio></div>' % url)
        if kind == 'text':
            content = self._raw_content()
            if not content:
                return ''
            truncated = len(content) > PREVIEW_TEXT_LIMIT
            text = self._decode_text(content[:PREVIEW_TEXT_LIMIT])
            if truncated:
                text += '\n\n... (%s)' % _('Preview truncated, download the file to read the rest.')
            return ('<pre style="margin:8px 0;padding:12px;background:#f8f9fa;'
                    'border:1px solid #e5e7eb;border-radius:8px;font-size:12px;'
                    'line-height:1.55;white-space:pre-wrap;word-break:break-word;'
                    'max-height:72vh;overflow:auto;">%s</pre>'
                    % html.escape(text))
        return ('<div class="text-muted" style="padding:16px 8px;">%s</div>'
                % _('This file type cannot be previewed here. Download it to open locally.'))

    def action_open_content(self):
        """Open the raw file in a browser tab (inline when possible)."""
        self.ensure_one()
        if not self.datas:
            raise UserError(_('This document has no file uploaded yet.'))
        return {
            'type': 'ir.actions.act_url',
            'url': '/documents/content/%s' % self.id,
            'target': 'new',
        }

    def action_open_system_viewer(self):
        """Download the file so the computer opens it with its default reader.

        A web page cannot start a local application by itself; handing the file
        over as an attachment is the closest the browser allows.
        """
        self.ensure_one()
        if not self.datas:
            raise UserError(_('This document has no file uploaded yet.'))
        return {
            'type': 'ir.actions.act_url',
            'url': '/documents/content/%s?download=1' % self.id,
            'target': 'self',
        }

    def action_download(self):
        self.ensure_one()
        if not self.datas:
            raise UserError(_('This document has no file uploaded yet.'))
        return {
            'type': 'ir.actions.act_url',
            'url': '/documents/content/%s?download=1' % self.id,
            'target': 'self',
        }