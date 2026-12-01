# 笃行（DuXing）Skills

让 AI「一次做对、结论可信、越用越强」的技能集。名字取自《中庸》：博学之，审问之，慎思之，明辨之，**笃行**之。

一套 PDCA 工作方法，封装为八个**平台无关的 SKILL.md 技能**，任何支持技能/指令机制的 AI 都可加载使用（Claude Skills、Cursor、YOYO Claw、自定义 GPTs 指令等）。

## 核心理念：PDCA 闭环

```
P (计划)  first-try-right   先对齐再动手，拒绝返工        ← 5W2H 定目标
D (执行)  mistake-notebook  动手前翻错题本，规避前车之鉴   ← 5S 维护
C (检查)  C1 evidence-first   溯源：每条结论有出处
         C2 info-credibility 置信卡：这条断言能说多硬（五维 20 分）
         C3 deliverable-verify  核验：换执行者看产物，输出 PASS/FAIL + 未验项
A (处置)  mistake-notebook  确认的坑立即记录；复发≥2 次固化成可跑检查（门禁）
        ↺ 错题回流，系统随使用自我进化
```

## 技能一览

| 技能 | PDCA 角色 | 一句话 |
|---|---|---|
| [duxing-core](skills/duxing-core/SKILL.md) | 编排层（可选） | 按 PDCA 调度各技能；检查阶段固定三道关（C1 溯源 / C2 强度 / C3 核验） |
| [first-try-right](skills/first-try-right/SKILL.md) | P · 计划 | 一遍成：5W2H 定目标 → 定路径 → 细化 → 需求卡（**含验收方案**），四级确认后才执行 |
| [evidence-first](skills/evidence-first/SKILL.md) | C1 · 溯源 | 证据优先：每条结论可溯源；七类触发场景（含「不存在/数量/因果」下结论前先取证） |
| [info-credibility](skills/info-credibility/SKILL.md) | C2 · 强度 | 十维 ICS 评外部信息 + 五维置信卡评自家断言；含可达性三档、每维取证渠道、检索式模板、境内外源清单、证据清单 |
| [deliverable-verify](skills/deliverable-verify/SKILL.md) | C3 · 核验 | 换执行者核交付物：可判定断言 → PASS/FAIL + 证据 + 未验项；验收器必须能说「不行」 |
| [mistake-notebook](skills/mistake-notebook/SKILL.md) | D/A · 执行与处置 | 错题本：确认的坑立即记；**复发≥2 次固化成可跑检查**（门禁/脚本），只写文档不算处置 |
| [skill-router](skills/skill-router/SKILL.md) | 装备层（可选） | 技能路由：动手前自动检索本机技能库，选对工具再开工 |
| [self-review](skills/self-review/SKILL.md) | 可选增强（默认不启用） | 自我复盘：用户授权的个人档案库，基于证据客观评价、认知纠偏，隐私三不进 |

六个功能技能（P/C1/C2/C3/A 各一件）各自独立可用；`duxing-core` 是可选的编排层，把 PDCA 串成闭环；`skill-router` 是可选的装备层，与 first-try-right 联动，在「定路径」阶段就为子任务标定执行技能，缺工具当场暴露不返工。`self-review` 与 `info-credibility` 为可选增强件，不启用不影响核心闭环。

## DSH 插件在哪个仓

DeepSeek Harness 的插件壳已拆到独立仓库：**[ZDYzhao/DuXing-for-DSH](https://github.com/ZDYzhao/DuXing-for-DSH)**。
本仓只管**技能规则本体**，不再带插件壳。

**改完技能不会自动进插件**，要同步一次：

```bash
git clone https://github.com/ZDYzhao/DuXing-for-DSH.git
cd DuXing-for-DSH && python3 tools/sync_skills.py ../duxing-repo   # 主仓路径按实际改
git add -A && git commit -m "sync skills from duxing@<commit>" && git push
```

插件仓的 `skills/` 是生成物、**不要手改**；`SKILLS_COMMIT` 记录这份副本取自主仓哪个提交，
对不上就是没同步——这也是判断"插件是不是最新"的唯一依据。

## 工具（tools/）

| 脚本 | 干什么 | 入口 |
|---|---|---|
| `validate.py`（tests/） | 静态校验：目录/文档/frontmatter/不变量/署名 | `python3 tests/validate.py` |
| `build_adapters.py` | 把 `skills/` 生成成各平台技能目录（只复制+换行，不改规则） | `python3 tools/build_adapters.py [--check]` |
| `install.py` | 安装技能，并**明确告知**哪两项默认不参与 | `python3 tools/install.py --dry-run` |
| `duxing-guard.py` | 平台无关门禁：stdin JSON，exit 0 放行 / exit 2 阻断 | `python3 tools/duxing-guard.py --selftest` |
| `gen_hooks.py` | 按平台生成 hook 配置样例（**未实测**） | `python3 tools/gen_hooks.py` |
| `check_delivery.py` | 校验产物里有没有评级块（`<!-- DUXING-REVIEW:start/end -->`） | `python3 tools/check_delivery.py <文件>` |
| `build_packages.py` | 打发行包（通用技能包 / 插件包） | `python3 tools/build_packages.py` |

Hook 落地必须实测，别信"配置写对了"：见 `docs/hooks-实测清单.md`。

## 平台无关：非 DSH 环境怎么用

**技能本体是纯 Markdown，不依赖任何运行时。** `dsh-duxing/` 只是 DSH 的适配壳（读 frontmatter 注册技能），
其它平台直接拿 `skills/<名字>/SKILL.md` 用即可，不需要装这个壳：

| 平台 | 怎么装 |
|---|---|
| DeepSeek Harness | 装 `dsh-duxing` 插件（读 `skills/` 注册 8 个技能），或把目录放进 `~/.dsh/skills/` |
| Claude Skills / Claude Code | 把 `skills/*/` 整个目录放进技能目录（`~/.claude/skills/` 或项目内） |
| Cursor / Windsurf 等 Rules | 把 `SKILL.md` 内容粘进 `.cursor/rules/*.mdc`，或按目录放自定义规则 |
| 任意支持系统提示词的工具 | 把需要的 `SKILL.md` 拼进系统提示，或作为首轮附件投喂 |
| 纯手工使用 | 直接打开 `SKILL.md` 照着做也能用——它的正文本身就是可执行的检查清单 |

两条注意：

1. **门禁（guards）不随包发布**：`duxing-core` 的 Step 0 提到 `~/.dsh/guards/run_guards.py`，
   那是本机环境的一部分；没有就跳过并注明「门禁不可用」，不影响其余规则。
2. **`skill-router` 需要一个技能索引**：`python3 scripts/build_index.py` 在本地生成 `scripts/index.json`
   （不入库、不随包发布），没生成时它按「无索引」降级。

## 交付自检

```bash
python3 tests/validate.py      # 静态校验：目录/文档/frontmatter/白名单/署名；有问题退出码 1
```

## 跨平台约定（读之前先看这一段）

**所有命令都按这个约定写，两种系统都能照做**：

- 路径一律用 `~/`（macOS / Linux 直接可用；Windows 的 PowerShell 也认 `~`，或换成 `%USERPROFILE%`）；
- 命令里的 `python3`：macOS / Linux 直接用；**Windows 换成 `python`**（有 `py` 启动器时用 `py -3`）；
- 换行：仓库里存的是 LF，Windows 上克隆后可能显示为 CRLF，不影响运行；
- 文件名含中文：仓库与发行包都用 UTF-8 存储，`unzip` / PowerShell `Expand-Archive` 都能正常解；
- 需要 Python 的地方：`tools/` 下脚本要求 **Python 3.9+**，只用标准库，不装任何第三方包；
- 不需要 Python 的地方：只要 `SKILL.md` 就能用——纯 Markdown，任何平台、任何模型都能读。

## 安装

**不要假设路径**：各平台的技能目录不同，装错位置等于没装。先看下表，或用 `tools/install.py --list-platforms` 查。

| 平台 | 技能放哪 | 说明 |
|---|---|---|
| Claude Code / Claude Skills | `~/.claude/skills/` | 官方技能目录；`--platform claude` 直接装 |
| Cursor | `.cursor/rules/` | Cursor 用 rules 不是 skills；用 `--target .cursor/rules` |
| DeepSeek Harness | `~/.dsh/skills/` | 也可以用 `DuXing-for-DSH` 插件一行装 |
| Codex CLI / Gemini CLI | 无统一技能目录 | 用 `--target` 指到它自己的配置目录，或把 `SKILL.md` 注入系统提示 |
| 任意聊天客户端 | 无需落盘 | 把 `SKILL.md` 内容拼进系统提示/首轮对话即可 |
| 鸿蒙 / 移动端 | 视客户端而定 | 一般只有指令层可用；`tools/` 里的脚本需要 Python，通常跑不了 |

```bash
python3 tools/install.py --list-platforms          # 先看表
python3 tools/install.py --platform claude         # 按平台预设装
python3 tools/install.py --target ~/my-agent/skills  # 自己指定
python3 tools/install.py --platform claude --dry-run # 只看不动
```

脚本装完会打印一段「哪些技能默认不参与」的告知（`info-credibility`、`self-review` 默认关），**别跳过那段**。

每个技能目录内含自己的 `README.md`（实战案例）和 `SETUP.md`（配置方法）。

## 目录结构

```
skills/
├── duxing-core/       # PDCA 编排层（可选）
├── first-try-right/    # P · 一遍成（含追问/技术选型参考文档）
├── evidence-first/     # C · 证据优先
├── mistake-notebook/   # D/A · 错题本（含 references/MISTAKES.md 实例）
├── skill-router/       # 装备层 · 技能路由（含索引构建脚本）
├── self-review/        # 可选增强 · 自我复盘（个人档案库）
└── info-credibility/   # 可选增强 · 信息可信度评分（ICS）
```

## 真实案例

功能技能均为开发当天实战验证：

- first-try-right：真实任务验证（邮件返工根因分析）→ [实录](skills/first-try-right/docs/transcripts.md)
- evidence-first：真实 bug 驱动（假核对结论被逐图推翻）→ [实录](skills/evidence-first/docs/transcripts.md)
- mistake-notebook：22 个真实 bug 记录的复盘 → [实录](skills/mistake-notebook/docs/transcripts.md)
- skill-router：105 技能全库索引 + 新鲜度快检当场抓到 105 vs 106 漂移 → [实录](skills/skill-router/docs/transcripts.md)
- info-credibility：群聊 CVE 汇总评 29 分（后人工核实 7 条仅 1 真）、苹果「暴雷」传言 18 分⚫（与一手市值数据矛盾触发封顶）→ [实录](skills/info-credibility/docs/transcripts.md)
- self-review：授权三选零数据接触建档实测 → [实录](skills/self-review/docs/transcripts.md)

## License

MIT — 见各技能目录内的 LICENSE 文件。