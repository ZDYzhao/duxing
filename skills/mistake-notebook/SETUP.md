# SETUP

## 依赖

**零依赖**。不需要安装任何 Python/Node 包，不需要网络，不需要密钥，运行时 **无需 pip install**。

## 环境

- 任意支持 Skill（SKILL.md）机制的客户端。本机验证环境：DeepSeek Harness；另验证过：YOYO Claw
- 操作系统：Windows / macOS / Linux 均可（纯提示词文档，无平台相关代码）
- 最佳效果需要助手具备文件读写能力；无写权限时降级为"输出条目请用户合并"

## 安装步骤

1. 解压 `mistake-notebook.zip`，确认目录名为 `mistake-notebook`，且 `SKILL.md` 位于该目录根部
2. 在客户端中导入：单个 Markdown 走「添加技能」，完整 ZIP 走「导入技能」
3. 在「我的技能」列表中启用 `mistake-notebook`

## 验证安装

新建对话，输入：「刚才你那个命令用错参数了，以后记住」。助手应先核实问题成立，再检索 MISTAKES.md 去重，然后按模板追加条目并回执"已记入错题本"。

## 文件说明

- `SKILL.md`：技能规则主文件
- `MISTAKES.md`：错题条目集（随使用增长，已预置 5 条真实种子条目）
- `README.md` / `SETUP.md` / `LICENSE` / `docs/`：交付文档


## 验证「时机五：固化」（v7.1 新增）

1. 在错题本里让同一个问题出现两次（或直接用已有的复发条目）；
2. 要求助手"按时机五处置"——预期它会产出一个能跑的检查，并**造一个反例证明该检查会 FAIL**；
3. 若已装门禁系统，运行 `python %USERPROFILE%\.dsh\guards\run_guards.py --list` 应能看到新登记的门禁；
4. 把对应故障造出来再跑一次，退出码应为 1；恢复后应为 0。

> 只写了一条"以后注意"、没有任何可执行检查的，视为未按时机五处置。
