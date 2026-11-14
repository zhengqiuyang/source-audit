<a id="top"></a>
<div align="center">

# source-audit · 信源审计

**发布前，把稿件里每个引用链接抓开，逐条核对——信源撑不撑得起你写的正文。**

For English readers: a pre-publish audit skill for Chinese listicle/review drafts. It fetches every cited link and grades each claim against the source's actual content.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Format: Agent Skill](https://img.shields.io/badge/format-Agent%20Skill-blue)](SKILL.md)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](scripts/extract_claims.py)

```bash
git clone https://github.com/zhengqiuyang/source-audit.git ~/.claude/skills/source-audit
```

[工作流](#工作流) · [裁决标准](#裁决标准) · [实测验收](#实测验收) · [明确不做什么](#明确不做什么) · [安装](#安装) · [FAQ](#faq)

</div>

---

盘点文、评测文、工具推荐——这类稿子的生命线不是文笔，是**你引用的链接撑不撑得起你写的正文**。最常见的翻车不是"写错了"，而是"把信源里没有的东西写成有"：README 没列平台清单，你写了三平台；教程没说支持某工具，你顺手带了一句。

source-audit 是一个 [Agent Skill](SKILL.md)：给它一篇带链接的草稿，它逐链接**实际抓取**信源内容，把正文断言逐条与信源原文对照，输出一份中文裁决报告——每条裁决都附信源原文引文，没有引文的裁决无效。

## 为什么不是"丢给聊天模型查一遍"

| | 直接丢给聊天模型 | source-audit |
|---|---|---|
| 核对方式 | 凭模型记忆，偶尔搜一下 | 逐链接实际抓取，禁止凭印象裁决 |
| 结论形态 | "大体没问题" | 六档裁决 × 逐条引文 |
| "信源没写" | 容易被当成"不支持" | ❓ 查无此项，与 ❌ 明确分开 |
| 降级的依据 | "我没翻到" | 全文搜索确认"全文都没有" |
| 你挂的链接 | 常被绕开，直接找"权威源" | 核的就是你引用的那个链接 |

<a id="工作流"></a>

## 工作流

```mermaid
flowchart LR
    A[抽取链接与断言] --> B[逐链接抓取信源]
    B --> C[逐断言比对引文]
    C --> D[六档裁决]
    D --> E[中文报告<br/>定稿前必改清单]
```

1. **抽取**：脚本从稿件里抽出全部链接和所在段落，agent 从中列出可核对断言（平台支持、版本号、依赖清单、功能列表、价格、日期、许可）。
2. **抓取**：GitHub 仓库抓 raw README，必要时用 GitHub API 元数据补核（许可、Releases 安装包）；普通网页抓正文。禁止凭搜索摘要或既有印象裁决。
3. **比对**：逐条断言与信源原文对照，每个裁决附定位到句的引文。
4. **裁决**：按下方标准给每条断言定档。
5. **报告**：摘要表 + 逐链接明细 + "定稿前必改"清单 + "补充机会"（信源里有、正文漏掉的信息）。默认不改稿，经确认才动手。

<a id="裁决标准"></a>

## 裁决标准

| 判定 | 定义 |
|---|---|
| ✅ 成立 | 信源原文明确支撑断言的全部关键点 |
| ⚠️ 存疑 | 信源只有部分支撑，或表述含糊需要额外来源 |
| ❌ 不成立 | 信源原文与断言明确矛盾 |
| ❓ 查无此项 | 断言提到的信息信源里找不到——信源没说，不是信源否认 |
| 🚫 信源不可达 | 重试后仍抓取失败，不做任何实质裁决 |
| ➖ 主观断言 | 偏好/体验类表述，不核查 |

> [!NOTE]
> **❓ 和 ❌ 是两回事。** 盘点文最常见的问题不是写错，而是"把信源里没有的东西写成有"。找不到时标 ❓，禁止升级成 ❌。裁决的完整边界案例（含易误判情形）见 [references/verdict-examples.md](references/verdict-examples.md)。

报告长这样（摘自一次真实验收）：

```
### [5] https://github.com/egoist/mygo-music
断言 3（支持 Windows、macOS 和 Linux）
  → README 未列平台清单
  → 按 SKILL.md 补核 GitHub Releases 元数据：
    v0.1.25 提供 .dmg / .exe / .deb / .rpm → ✅
结论：✅（依据是 Releases 元数据而非 README 正文）
```

<a id="实测验收"></a>

## 实测验收

2026-11-15，用一个**全新上下文**的 agent 对一篇真实的开源盘点稿（5 条链接）跑完整流程，与人工逐仓库审计的答案对卷：

| 指标 | 结果 |
|---|---|
| 断言判定 | 33 条中 32 条正确 |
| 链接抓取 | 5/5 实抓成功，零失败、零印象裁决 |
| 超过人工审计 | 2 处：抓出人工漏掉的"信源未提其它 Agent 工具"❓；平台断言用 Releases 元数据找到比人工更强的证据 |
| 误判 | 1 处过度降级（只看一个章节就下结论），已回写为纪律"降级前扫全信源" |

> [!TIP]
> 验收夹具含未发布稿件原稿，不随仓库发布；裁决标准与报告模板见 [SKILL.md](SKILL.md)，边界案例见 [references/verdict-examples.md](references/verdict-examples.md)。

<a id="明确不做什么"></a>

## 明确不做什么

审校是一条流水线，本 skill 只占一个工位，混着做会让每项都做不深：

| 需求 | 本 skill | 建议交给 |
|---|---|---|
| 错别字 / 病句 | ❌ 不做 | [chinese-grammar-proofreader](https://github.com/orange4664/chinese-grammar-proofreader)、商业校对工具 |
| 去 AI 味 | ❌ 不做 | [humanizer](https://github.com/blader/humanizer) |
| 公众号排版 | ❌ 不做 | [gzh-design-skill](https://github.com/isjiamu/gzh-design-skill) |
| 选题到发布全流程 | ❌ 不做 | [wechat-article-skills](https://github.com/aiworkskills/wechat-article-skills) |
| "我说的对不对"（声明级核查） | ❌ 不做 | [fact-checker 类 skill](https://github.com/machug/fact-checker) |

本 skill 只回答一个问题：**你引用的链接，撑不撑得起你写的正文。** 这件事在上述工具里都不覆盖——它们要么核对"声明 vs 权威源"，要么查链接死活，没有一个真的打开你挂的链接核对内容。

<a id="安装"></a>

## 安装

```bash
# Claude Code
git clone https://github.com/zhengqiuyang/source-audit.git ~/.claude/skills/source-audit

# ZCode 等支持 ~/.agents/skills 的环境
git clone https://github.com/zhengqiuyang/source-audit.git ~/.agents/skills/source-audit
```

然后开一个新会话，说：

```
用 source-audit 审这篇：D:\ drafts\my-article.md
```

> [!WARNING]
> 运行环境要求：Agent 能抓取网页（含 GitHub raw / API）并运行 Python 3.8+。脚本只用标准库，无第三方依赖（实测 3.12）。Windows 下**不要用 `>` 重定向收脚本的 JSON 输出**（控制台编码可能把 UTF-8 损坏成 GBK），用 `-o` 参数让脚本直接写文件。

<a id="faq"></a>

## FAQ

<details>
<summary>英文稿件能用吗？</summary>
工作流语言中立，信源是英文照样核对；但报告模板和边界案例按中文稿件设计，英文报告的措辞未做适配。
</details>

<details>
<summary>它会不会直接改我的稿子？</summary>
默认只出报告和建议；经你确认后才动手修改，且修改仅限裁决涉及的断言句。
</details>

<details>
<summary>需要 API key 吗？</summary>
不需要。抓取用的是 Agent 自带的网页工具和 GitHub 匿名 API 额度；脚本无第三方依赖。
</details>

<details>
<summary>它和"声明级事实核查"的区别？</summary>
fact-checker 类 skill 核对"你说的对不对"（声明 → 权威源）；source-audit 核对"你引用的链接撑不撑得起你说的"（链接 → 声明）。方向相反，互补不替代。
</details>

## License

[MIT](LICENSE)
