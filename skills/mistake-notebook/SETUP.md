# SETUP

## 依赖

**零依赖**。不需要安装任何 Python/Node 包，不需要网络，不需要密钥，运行时 **无需 pip install**。

## 环境

- 任意支持 Skill（SKILL.md）机制的 YOYO Claw 客户端（开发验证版本：荣耀 AI 智造创新赛赛事专用包）
- 操作系统：Windows / macOS / Linux 均可（纯提示词文档，无平台相关代码）
- 最佳效果需要助手具备文件读写能力；无写权限时降级为"输出条目请用户合并"

## 安装步骤

1. 解压 `mistake-notebook.zip`，确认目录名为 `mistake-notebook`，且 `SKILL.md` 位于该目录根部
2. 在 YOYO Claw 中：单个 Markdown 可从技能页面添加解析；完整 ZIP 从 Bot 设置 → 我的技能 → 导入
3. 在「我的技能」列表中启用 `mistake-notebook`

## 验证安装

新建对话，输入：「刚才你那个命令用错参数了，以后记住」。助手应先核实问题成立，再检索 MISTAKES.md 去重，然后按模板追加条目并回执"已记入错题本"。

## 文件说明

- `SKILL.md`：技能规则主文件
- `MISTAKES.md`：错题条目集（随使用增长，已预置 5 条真实种子条目）
- `README.md` / `SETUP.md` / `LICENSE` / `docs/`：交付文档
