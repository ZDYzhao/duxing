# SETUP

## 依赖

**零依赖**。不需要安装任何 Python/Node 包，不需要网络，不需要密钥，运行时 **无需 pip install**。

## 环境

- 任意支持 Skill（SKILL.md）机制的 YOYO Claw 客户端（开发验证版本：荣耀 AI 智造创新赛赛事专用包）
- 操作系统：Windows / macOS / Linux 均可（纯提示词与文档，无平台相关代码）

## 安装步骤

1. 解压 `first-try-right.zip`，确认目录名为 `first-try-right`，且 `SKILL.md` 位于该目录根部
2. 在 YOYO Claw 中：单个 Markdown 可从技能页面添加解析；完整 ZIP 从 Bot 设置 → 我的技能 → 导入
3. 在「我的技能」列表中启用 `first-try-right`

## 验证安装

新建对话，输入：「帮我做一个三天的旅行计划，先确认再做」。应触发第 1 级「定目标」确认卡片（🧭 第1级 · 目标），而不是直接输出行程。

## 支撑文件说明

- `references/grill.md`：想法打磨追问框架（来源：B 站 UP 主「卡普迪姆」，已获引用并署名）
- `references/architect.md`：技术选型比较框架（同上来源）
- 正文中以 `{{skill_root}}/references/...` 引用，无硬编码绝对路径
