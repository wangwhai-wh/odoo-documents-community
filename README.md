# Documents (Community) — Odoo 20

Odoo Community 没有企业版 Documents，本模块提供轻量替代：多级文件夹、标签、在线预览与计数。

![文件夹看板](docs/images/07-folder-kanban.png)

## 功能

- **文件夹树**：多级父子关系，自动计算完整路径与层级；
- **文档**：任意文件上传，记录大小、类型、上传人、联系人、备注；
- **标签**：多标签分类与颜色；
- **在线预览**：图片、PDF、文本、媒体通过 `/documents/content/<id>` 直接在表单内预览；
- **计数口径**：`document_count` 为本级，`total_document_count` 含全部子目录，列表/表单/看板统一展示；
- **无扩展名识别**：按文件内容嗅探（`%PDF`、PNG/JPEG/GIF/WEBP 魔数、ZIP、可打印文本）；
- **多公司 + 两级权限**：Documents User / Manager。

![文档列表](docs/images/06-document-list.png)

## 安装

```bash
cp -r documents_community /opt/odoo-addons/
sudo systemctl stop odoo
sudo -u odoo /usr/bin/odoo -c /etc/odoo/odoo.conf -d <db> -i documents_community --stop-after-init
sudo systemctl start odoo
```

## 修复记录（20.0.1.3.0）

| 问题 | 影响 | 修复 |
| --- | --- | --- |
| 父文件夹计数只算本级 | 目录里明明有文件却显示 0 | 新增 `total_document_count`（`parent_path =like` 搜子树 + `search_count`），三处视图改用合计值 |
| 无扩展名文件 mimetype 判为 octet-stream | 扫描件无法预览 | `_compute_file_info` 改用 `_raw_content()`，octet-stream 时调用 `_sniff_mimetype()` 按魔数识别 |
| 卡片名称与路径挤一行、根目录名称重复 | 可读性差 | 文档卡片改两行式（名称 / 文件夹图标 + 路径）；文件夹卡片路径 `t-if` 判重 |

完整技术说明见 [docs/技术指南.md](docs/技术指南.md)，操作说明见 [docs/用户指南.md](docs/用户指南.md)。

## 多语言

- 内置 `i18n/zh_CN.po` 与 `i18n/documents_community.pot`：界面标签、按钮、报错与 chatter 消息均已汉化。
- 升级后刷新译文：`sudo -u odoo /usr/bin/odoo -c /etc/odoo/odoo.conf -d <db> -u documents_community --i18n-overwrite --stop-after-init`。
- 仓库内文档截图取自英文界面，中文环境下同样的按钮与提示显示为中文。

## 许可

LGPL-3.0，见 [LICENSE](LICENSE)。
