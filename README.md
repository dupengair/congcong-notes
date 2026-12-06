# 葱葱的笔记本

个人 Obsidian 学习笔记库。

## 内容

| 目录 | 说明 |
|---|---|
| `数学/` | 数学学习笔记（课程与学习方法、数学思维等） |
| `编程/` | 编程入门学习笔记（vibe coding、Claude Code 入门等） |
| `Python/` | Python 学习笔记（基础语法、流程控制、字典与函数、类等） |

## 图片附件管理

使用 [Custom Attachment Location](https://github.com/RainCat1998/obsidian-custom-attachment-location) 插件统一管理图片：

- 存储路径：笔记所在目录下的 `assets/<笔记名>/`
- 命名格式：`file-YYYYMMDDHHmmssSSS.<扩展名>`
- 笔记中以 Markdown 格式引用：

```markdown
![](assets/<笔记名>/file-20261206183847857.png)
```

带尺寸参数时使用 Obsidian 官方语法（宽度放 alt 位）：`![|314](assets/...)`。

## 工具

- `tools/migrate_images.py` — 存量图片迁移工具（历史迁移已完成，存档备查）

```bash
python tools/migrate_images.py --dry-run --all   # 演练（不改动文件）
python tools/migrate_images.py --check           # 全局自检
```

## 同步说明

- `.gitignore` 遵循 Obsidian Git 官方建议：工作区布局、插件本地数据、缓存不入库
- 插件列表、主题、主配置随仓库同步，保证多设备体验一致
- `.claudian/sessions/`（Claude 会话记录）不入库

## 使用方式

Clone 后用 [Obsidian](https://obsidian.md/) 打开库根目录即可；首次打开建议安装 `community-plugins.json` 中列出的社区插件。
