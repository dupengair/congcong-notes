# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 这是什么仓库

这是一个 **Obsidian 个人笔记库**（葱葱的笔记本），不是软件项目——没有构建、测试、lint 流程。内容为中文学习笔记（`数学/`、`编程/`、`Python/`）。与用户交流及撰写笔记内容均使用中文。

## 图片附件管理规则

库通过 **Custom Attachment Location** 插件统一管理图片：

- 存储路径：笔记所在目录下的 `./assets/{{noteFileName}}/`（`assets` 与笔记同级，按笔记名分子目录）
- 文件命名：`file-YYYYMMDDHHmmssSSS.<原扩展名>`（如 `file-20261206183847857.png`）
- 笔记引用格式：**Markdown 格式** `![](assets/<笔记名>/file-xxx.png)`；尺寸参数放 alt 位 `![|314](assets/...)`（Obsidian 官方语法）
- 参考范例：`数学/课程与学习方法_2026-12-04.md`

新插入图片请遵循以上规则；不要使用 `![[Pasted image xxx.png]]` 式的库附件引用。

## 笔记操作约定

- 笔记间引用用 Wiki-link `[[笔记名]]`；**图片嵌入用 Markdown 格式**（见上）
- 移动/重命名笔记时，同步处理其 `assets/` 子目录，并保持引用路径有效
- `tools/migrate_images.py` 为历史迁移工具（存量图片已迁移完毕），仅存档备查；迁移映射记录在 `tools/migration_map.json`
- `.obsidian/` 为主配置：`workspace*`、插件 `data/`、`cache/` 已被 .gitignore 排除，其余（插件列表、主题、配置）随仓库同步
- `.claudian/sessions/` 是 Claude 会话记录，已 gitignore，勿提交
