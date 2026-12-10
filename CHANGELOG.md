# Changelog

## 20.0.1.3.1 (2026-12-10)

### 修复
- 补齐 zh_CN 翻译：分组标题、状态守卫报错、chatter 提示全部汉化。
- 修正 po 条目缺 `#: code:addons/...` 引用与 `#. odoo-python` 注释导致译文不生效；重新导出 `documents_community.pot`，避免 `polib.merge` 把新条目标为 obsolete。

## 20.0.1.3.0 (2026-12-10)

### 修复
- 新增 `total_document_count`（含子目录合计），列表/表单/看板统一展示，解决父目录存在子目录文档却显示 0。
- `_compute_file_info` 改用 `_raw_content()` 并按魔数嗅探类型，解决无扩展名扫描件预览失败。
- 文档卡片改为两行式（名称 / 文件夹图标 + 路径）；文件夹卡片根目录不再重复显示名称。

### 测试
- 父目录合计 4、本级 0；无扩展名 PNG 识别为 image、无扩展名 PDF 识别为 pdf。

## 20.0.1.2.0
- 预览服务 `/documents/content/<id>` 支持图片、PDF、文本。

## 20.0.1.0.0
- 初版：文件夹树、文档、标签、权限。
