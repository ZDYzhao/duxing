# SETUP

## 依赖

- 运行时索引构建脚本需要 **Python 3.8+**（推荐通过 `uv run` 执行，自动解决解释器）
- 脚本仅使用 Python 标准库，**无需 pip install**，不需要网络，不需要密钥

## 环境

- 任意支持 Skill（SKILL.md）机制的客户端。本机验证环境：DeepSeek Harness；另验证过：YOYO Claw
- 操作系统：Windows 开发验证；脚本为纯标准库，macOS / Linux 理论可用
- 需要助手具备：Shell 命令执行、文件读写两类工具

## 安装步骤

1. 解压 `skill-router.zip`，确认目录名为 `skill-router`，且 `SKILL.md` 位于该目录根部
2. 在 YOYO Claw 中：完整 ZIP 从 Bot 设置 → 我的技能 → 导入
3. 在「我的技能」列表中启用 `skill-router`
4. 首次使用前让助手执行一次索引构建：`uv run scripts/build_index.py`（约秒级，扫描本机全部技能库）

## 验证安装

新建对话，输入：「帮我写一条小红书笔记」。助手应先静默快检索引，然后输出一张「🧭 技能路由卡」，主选命中小红书创作类技能，而不是直接动笔写。

## 文件说明

| 文件 | 说明 |
|---|---|
| `SKILL.md` | 技能主文档（路由协议） |
| `scripts/build_index.py` | 索引构建器（标准库，增量更新，支持 `--check` 新鲜度快检） |
| `scripts/config.json` | 扫描根目录配置（`scan_roots` 支持通配符，可随时增删） |
| `scripts/index.json` | 预生成的技能索引（缓存，过期自动重建） |
