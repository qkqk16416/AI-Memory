# 批量补录工作记忆（原材料区）

把**今年工作**的原始材料放进本目录（`.md` / `.txt`），再运行：

```powershell
cd C:\memory\AI-Memory
.\.venv\Scripts\python tools\import_work_dump.py
.\.venv\Scripts\python tools\process_inbox.py
```

## 适合放什么

- 项目总结、周报、月报（复制成文本或导出 Markdown）
- 每个项目一个文件，例如：`2026-客户A-前端重构.md`
- 从 Notion / 飞书 / 语雀 **导出 Markdown** 后拷贝进来
- 一份「年终总结」长文也可以（脚本会按 `##` 标题拆条）

## 文件建议格式

```markdown
# 项目名

## 背景
...

## 我负责的前端工作
...

## 关键决策
...

## 成果
...
```

导入后会进入 `00-Inbox`，再由 `process_inbox.py` 分类到 `02-Projects` / `03-Knowledge` 等。

桌面「知识文档」整库导入：

```powershell
python tools\import_desktop_knowledge.py
```

**不要**放入密码、密钥、未脱敏的客户机密。