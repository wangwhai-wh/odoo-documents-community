# -*- coding: utf-8 -*-
# Part of Odoo Community Extension. See LICENSE file for full copyright and licensing details.
{
    'name': 'Documents (Community)',
    'version': '20.0.1.3.1',
    'category': 'Productivity/Documents',
    'summary': 'Folder-based document center: categories, tags, attachment storage and quick search',
    'description': """
Documents (Community)
=====================

Odoo Community does not ship the enterprise Documents app. This module
provides a lightweight replacement:

* Folder tree: multi-level parent/child folders with computed complete name
  and document counters
* Documents: upload any file, track size, type, uploader, contact and notes
* Tags: multi-tag classification with color index
* Content preview: images, PDF (embedded viewer), text and media files are
  shown directly in the form view through /documents/content/<id>
* Multi-company: every record is isolated per company
* Access rights: two levels, Documents User and Documents Manager
""",
    'author': 'wangwhai-wh',
    'website': 'https://github.com/wangwhai-wh/odoo-documents-community',
    'license': 'LGPL-3',
    'depends': ['base', 'web'],
    'data': [
        'security/documents_security.xml',
        'security/ir.access.csv',
        'views/documents_tag_views.xml',
        'views/documents_document_views.xml',
        'views/documents_folder_views.xml',
        'views/documents_menus.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}