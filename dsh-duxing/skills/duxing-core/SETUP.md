# SETUP · duxing-core

## 依赖

**零依赖**。不需要安装任何 Python/Node 包，不需要网络，不需要密钥。
（唯一的可选依赖：若启用「固化」能力里的门禁脚本，需要 Python 3 标准库环境；不装也能用其余功能。）

## 环境

- 任意支持 Skill（SKILL.md）机制的客户端（本方案不绑定平台）
- 操作系统：Windows / macOS / Linux 均可（纯提示词与文档，无平台相关代码）

## 安装步骤

1. 解压 `duxing-core.zip`，确认目录名为 `duxing-core`，`SKILL.md` 位于该目录根部
2. 导入到技能库（完整 ZIP 走"导入技能"；单个 Markdown 走"添加技能"）
3. 在技能列表中启用 `duxing-core`
4. **建议同时启用 C 阶段三道关对应的技能**，否则对应关卡会静默跳过、交付里注明"该项未验"：
   - C1 → `evidence-first`
   - C2 → `info-credibility`（置信卡）
   - C3 → `deliverable-verify`
   - P → `first-try-right`；D/A → `mistake-notebook`

## 验证安装

**验证 P（计划）**：新建对话，输入「帮我策划一场 30 人的班级秋游」。
预期：先出 `🧭 第1级` 确认卡（预填方案 + 分叉点选项），而不是直接输出完整方案。

**验证 C（三关都在）**：输入「帮我做个本周销售分析报告，输出文件给我」并附一张表。
预期交付时同时出现三段：

```
✅ 结果：…
📊 置信卡：B 15/20（来源3 / 可复现4 / 交叉2 / 时效3 / 口径3；扣分理由…）
🔍 自主核验：PASS 3 / FAIL 1 / 未验 1
```

只要缺其中一段，说明对应技能没启用或没被触发（不是"通过"）。

**验证「固化」**：把状态文件的「最后更新」改成 4 天前，再跑
`python %USERPROFILE%\.dsh\guards\run_guards.py`，应见 `FAIL resume_card`。

## 支撑文件说明

- 本技能无 `references/`；全部编排规则在 `SKILL.md` 正文
- 三条能力的细则在各自技能里：
  - 固化 → `mistake-notebook/references/固化-可复用检查.md`
  - 置信卡 → `info-credibility/references/置信卡-五维评分.md`
  - 核验 → `deliverable-verify/references/核验清单与检查器.md`
- 门禁系统（可选）：`~/.dsh/guards/` 下的 `run_guards.py` + `guard_manifest.json` + `guard_*.py`

## 验证「子代理优先」（v3.3）

1. 给一个含两个互不依赖的检查任务（例："核一下这两个文件夹里有没有同名但内容不同的文件"）；
2. 预期：把两件事**并行**派出（一次派两个），而不是串行做完一个再做一个；
3. 子代理只回结论，最终落盘与汇总由主会话负责；一句话问答、单步操作不应派。

## 验证「验收方案在 P 阶段」（v3.3）

输入一个多步骤任务，预期第 4 级卡片里同时出现：交付物类型 / 检查器（优先现成）/ 判定断言 / 核验者（G1–G4）。
