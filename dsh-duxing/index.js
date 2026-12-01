/**
 * dsh-duxing —— 「笃行」技能包（DeepSeek Harness 插件）。
 *
 * 职责只有一个：把随包 `skills/` 里的五个技能注册成一个技能提供方，
 * 让它们出现在 DSH 的技能目录里（模型可调用、用户可点名加载）。
 *
 * 它**不注册任何工具**，也不改模型的系统提示；技能正文全在 `skills/`，
 * 要改技能就改那边，本文件只是壳。
 *
 * 元数据（name / description）一律从各技能 `SKILL.md` 的 YAML frontmatter 现读，
 * 不在 JS 里再写一份，避免"代码里说一套、技能文件里说一套"。
 *
 * 提供方形状参考 dsh-mech-workbench 的 `createSkillProvider()` / `skillPath()`
 * （同一套 DSH `skills.registerProvider` 契约），只保留注册技能所需的最小逻辑，
 * 去掉工具与 Python 侧依赖。
 *
 * @module dsh-duxing
 */

import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

/** Cordis 插件名，与 package.json / cordis.patch.yml 的 id 保持一致。 */
export const name = 'dsh-duxing'

/**
 * 硬依赖：技能注册表。DSH 的 `skills` 服务就绪后本插件才 apply，
 * 因此 `ctx.skills` 在 apply 内可用。
 */
export const inject = ['skills']

/** 技能提供方名，也是技能在目录里的来源标记。 */
const PROVIDER_NAME = 'dsh-duxing'

/** 随包技能清单：目录名必须与 SKILL.md 里声明的 `name` 一致。 */
const SKILL_NAMES = [
  'duxing-core',
  'first-try-right',
  'evidence-first',
  'info-credibility',
  'deliverable-verify',
  'mistake-notebook',
  'skill-router',
  'self-review',
]

/** 与 DSH `BUNDLED_SKILL_RANK` 对齐：随包技能的标准优先级。 */
const BUNDLED_RANK = 600

/**
 * 解析随包技能里的相对路径（相对本模块，不依赖进程 cwd）。
 *
 * @param skillName - 技能目录名。
 * @param parts - 目录内的相对路径片段。
 * @returns 绝对路径。
 */
function skillPath(skillName, ...parts) {
  return fileURLToPath(new URL(`./skills/${skillName}/${parts.join('/')}`, import.meta.url))
}

/**
 * 读 `SKILL.md` 顶部的 YAML frontmatter。
 *
 * 只认两件事：单行 `name:` 与单行 `description:`（技能规范要求 description 单行，
 * 因此这里不做多行块标量解析）。
 *
 * @param raw - 文件全文。
 * @returns `{ name, description, bodyStart }`，`bodyStart` 是正文起始偏移。
 * @throws frontmatter 缺失或字段不全时抛出。
 */
function frontmatter(raw) {
  const match = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(raw)
  if (!match) throw new Error('skill 缺少 YAML frontmatter')
  const text = match[1]
  const name = /^name:\s*(.+?)\s*$/m.exec(text)?.[1]
  const quoted = /^description:\s*"([^"]*)"\s*$/m.exec(text)?.[1]
  const plain = /^description:\s*(?!["'])(.+?)\s*$/m.exec(text)?.[1]
  const description = quoted ?? plain
  if (!name || !description) throw new Error('skill frontmatter 需要 name 与单行 description')
  return { name, description, bodyStart: match[0].length }
}

/**
 * 建立技能提供方：`list()` 给目录摘要，`get()` 按候选惰性读正文。
 *
 * 目录里出现的一律是本包 `skills/` 下的技能；文件缺失或 frontmatter 非法只跳过该技能
 * （技能是可选资源，不该让整包加载失败），并在控制台留一行告警。
 *
 * @param control - DSH 传入的注册生命周期控制（本插件不需要，签名保持兼容）。
 * @returns 技能提供方对象。
 * @throws 一个技能都没建成时抛出（装了却什么都不提供，属于安装损坏，必须显式失败）。
 */
export function createSkillProvider(control) {
  void control
  const candidates = []
  for (const skillName of SKILL_NAMES) {
    const directory = skillPath(skillName)
    const body = join(directory, 'SKILL.md')
    if (!existsSync(body)) {
      console.warn(`[dsh-duxing] 缺少技能文件，已跳过：${body}`)
      continue
    }
    try {
      const metadata = frontmatter(readFileSync(body, 'utf8'))
      if (metadata.name !== skillName) {
        throw new Error(`SKILL.md 里声明的是 ${metadata.name}，与目录名 ${skillName} 不一致`)
      }
      candidates.push({
        path: body,
        name: skillName,
        description: metadata.description,
        invocation: { modelInvocable: true, userInvocable: true },
        provider: PROVIDER_NAME,
        source: 'bundled',
        resourceBase: { kind: 'directory', path: directory },
        rank: BUNDLED_RANK,
        locator: { body, bodyStart: metadata.bodyStart },
      })
    } catch (error) {
      console.warn(`[dsh-duxing] 技能 ${skillName} 读取失败，已跳过：${error?.message ?? error}`)
    }
  }
  if (!candidates.length) {
    throw new Error('dsh-duxing: skills/ 下一个技能都没读出来，安装可能不完整')
  }
  return {
    name: PROVIDER_NAME,
    list: () => Promise.resolve(candidates),
    async get(candidate, options = {}) {
      const selected = candidates.find(
        (item) => item.name === candidate?.name && item.provider === candidate?.provider,
      )
      if (!selected) return undefined
      const { rank: _rank, locator, ...summary } = selected
      void options
      return {
        ...summary,
        content: readFileSync(locator.body, 'utf8').slice(locator.bodyStart).trim(),
      }
    },
  }
}

/**
 * 注册技能提供方。
 *
 * @param ctx - Cordis 插件上下文（已注入 `skills`）。
 */
export function apply(ctx) {
  const skills = ctx.skills ?? (typeof ctx.get === 'function' ? ctx.get('skills') : undefined)
  if (!skills || typeof skills.registerProvider !== 'function') {
    throw new Error('dsh-duxing: 当前宿主没有 skills.registerProvider，无法注册技能')
  }
  skills.registerProvider(createSkillProvider)
}
