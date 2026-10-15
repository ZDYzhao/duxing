# SETUP

## 依赖

**零依赖**。不需要安装任何 Python/Node 包，不需要网络，不需要密钥，运行时 **无需 pip install**。

## 环境

- 任意支持 Skill（SKILL.md）机制的 YOYO Claw 客户端（开发验证版本：荣耀 AI 智造创新赛赛事专用包）
- 操作系统：Windows / macOS / Linux 均可（纯提示词与文档，无平台相关代码）

## 安装步骤

1. 解压 `duxing-core.zip`，确认目录名为 `duxing-core`，且 `SKILL.md` 位于该目录根部
2. 在 YOYO Claw 中：单个 Markdown 可从技能页面添加解析；完整 ZIP 从 Bot 设置 → 我的技能 → 导入
3. 在「我的技能」列表中启用 `duxing-core`
4. **建议同时导入并启用三个功能技能**（first-try-right、evidence-first、mistake-notebook），编排层才能完整调度 PDCA 闭环；单独启用本技能也能工作，但对应阶段退化为通用提醒

## 验证安装

新建对话，输入：「帮我策划一场 30 人的班级秋游」。应触发第 1 级确认卡片（🧭 第1级 · 目标，含预填方案与分叉点选项），而不是直接输出完整方案。

## 支撑文件说明

- 本技能无 references/ 支撑文件，全部编排规则在 `SKILL.md` 正文
- 功能技能细则分别以各自 SKILL.md 为准
