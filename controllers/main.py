# -*- coding: utf-8 -*-
# Part of Odoo Community Extension. See LICENSE file for full copyright and licensing details.

from urllib.parse import quote

from odoo import http
from odoo.http import request


def _content_disposition(kind, filename):
    """Build a Content-Disposition header that survives non-ASCII names."""
    fallback = ''.join(
        char if char.isascii() and char not in '"\\' else '_'
        for char in (filename or 'document')
    ) or 'document'
    return "%s; filename=\"%s\"; filename*=UTF-8''%s" % (
        kind, fallback, quote(filename or 'document'))


class DocumentsContentController(http.Controller):

    @http.route(['/documents/content/<int:document_id>'], type='http',
                auth='user', methods=['GET'])
    def document_content(self, document_id, download=None, **kwargs):
        """Serve the stored file inline, so the form view can embed it."""
        document = request.env['documents.document'].browse(document_id).exists()
        if not document:
            raise request.not_found()
        content = document._raw_content()
        if not content:
            raise request.not_found()
        filename = document.filename or document.name or 'document'
        mimetype = document.mimetype or 'application/octet-stream'
        kind = 'attachment' if download else 'inline'
        return request.make_response(content, headers=[
            ('Content-Type', mimetype),
            ('Content-Length', str(len(content))),
            ('Content-Disposition', _content_disposition(kind, filename)),
            ('Cache-Control', 'private, max-age=300'),
        ])