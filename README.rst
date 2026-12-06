.. image:: https://odoo-community.org/logo.png

=====================
Documents (Community)
=====================

Lightweight replacement for the enterprise *Documents* app, for Odoo 20.0
Community.

Features
========

* Folder tree with unlimited depth, computed complete path and document count
* Documents: upload any file, track size, MIME type, uploader, contact and notes
* Tags with color index, multi-tag classification
* Kanban, list, form and search views, download button on the form
* Content preview on the form: images and PDF are rendered inline, text files
  (txt/csv/md/json/xml/…) are shown as readable text, audio and video get a
  player; the file is streamed by ``/documents/content/<id>``
* *Open in System Viewer* hands the file to the browser as a download so the
  computer opens it with its default application (a web page cannot launch a
  local program directly)
* Multi-company isolation, two access levels (User / Manager)

Configuration
=============

#. Install the module, then open *Documents > Configuration > Folders* to build
   your folder tree and *Tags* to define your classification.
#. Grant *Documents / Manager* to the users who maintain folders and tags.

Usage
=====

Open *Documents*, click *Upload your first document*, pick a folder, attach the
file and save. Use the search bar to filter by tag, uploader, image/PDF or date.

The form opens on the *Content* tab, which shows the file itself: a PDF is
embedded in the page, an image is scaled to the width, a text file is displayed
as monospace text (the first 200 KB), audio and video get a player. Files that
cannot be rendered (Office documents, archives, …) show a hint, and the
*Open in New Tab* / *Download* buttons are always available.

Bug Tracker
===========

Bugs are tracked on the project issue tracker.

Credits
=======

License: LGPL-3. See the ``LICENSE`` file.