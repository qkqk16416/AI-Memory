---
id: knowledge-2026-git-evidence
type: knowledge
title: 2026 四项目 Git/代码佐证摘要
tags: [2026, Git, 项目, 佐证]
updated: 2026-12-30
source: cursor
status: active
---

# 2026 四项目 Git/代码佐证摘要

路径根目录：`C:\eccom\前端项目`。统计口径以 **2026-01-01 ~ 2026-12-30** 为主；与自评交叉验证。

## 总览

| 项目 | 目录 | Git | 你在 2026 的提交（约） | 活跃高峰 |
|------|------|-----|------------------------|----------|
| AGS MBR | `dgweb` | **无** | 仅能看文件时间戳 | 2026-05、06、09 |
| 中建中环 | `zjzh-admin-web` | 有 | **11**（作者 sizhe.wang） | 2026-09 ~ 12 |
| 壳牌消防 | `firefighting-web` | 有 | **61** / 全库 96 | 2026-09 ~ 10 |
| AGS QuickSight | `glue` | 有 | **6**（作者 切克切克） | 2026-07 ~ 08 |

本地另有汇总稿：`C:\eccom\前端项目\2026-工作内容汇总.md`（2026-12-17 生成）。

## dgweb（AGS MBR）

- 包名 `@amzn/service-offering-frontend`，Vite + React + Ant Design。
- 核心页面：`EditorPage`（16:9 幻灯片编辑）、`MonitorPage`；`exportService` PPT 导出；SSO（`AuthContext`）。
- 组件侧：`SectionTreeView`、`SectionEditor`、`MetricsManager`、`ModulesManager`、`Knowledge` 弹窗等，对齐用户侧 + Admin 模板/知识能力。
- **无 Git**：不能按 commit 归因；2026 文件触碰约 116 个（含 dist），src 为主。

## firefighting-web（壳牌）

sizhe.wang 2026 提交主题聚类：

- **9 月（32）**：生产配置、用户管理菜单、附件预览、Demaas/平台集成类迭代。
- **10 月（22）**：**油泵子系统**从 0 到 1（设备管理、配置、测点）、权限与菜单管控、告警/图表/缓存/Sonar 优化。
- **11~12 月**：Demaas 跳转油泵、光纤红线、Vite 升级、Docker、CSV 导出、mend 扫描整改。

## zjzh-admin-web（中建中环）

sizhe.wang 主要提交链：

- 08：三端初始化后的**红外巡检照片**与样式。
- 09：**大屏自适应**、**组织树与权限**、**小程序权限系统**。
- 10：`detailArea` **重构拆分**、清理 console、README。
- 11：**整体重构拆分**、**React + Next 升级**。
- 12：**体验账户大屏免登**、时间维度选择器。

## glue（QuickSight / ETL）

- 仓库 2026 总提交约 74，主作者是 ahao；你以 **切克切克** 身份约 **6** 条。
- 你的提交集中在：**traffic_source** 修复与 CSV、**ODS 数据缺口验证**、**8 月报表 / download**。
- 与自评中「指标口径、对账、月度报表」一致，前端侧更多体现为脚本/数据链协作（非 dgweb 型 UI 仓库）。

## 使用说明

以后讨论具体项目时，可优先引用本笔记 + `02-Projects` 下各项目卡片；需要 commit 明细时打开各仓库 `git log` 或上述本地汇总 md。