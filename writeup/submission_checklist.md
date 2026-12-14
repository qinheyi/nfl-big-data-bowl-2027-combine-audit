# NFL BDB 2027 — 提交清单（按官方表单逐字整理）

来源：`competitions/nfl-submission-form-verbatim-2026-12-14.md`（登录状态下抓取的官方表单逐字）。
本清单是 01/03 → 01/06 那一周的工作清单，每一项都对应表单里的一个控件或一段原文。

## 一、官方 checklist 本身就是 5 项

表单底部原文：`Submission Checklist — 0 of 5 complete.` / `Complete all items to submit this writeup.`

| # | 表单项 | 硬约束（逐字） | 我们的状态 |
| --- | --- | --- | --- |
| 1 | **Title** | `0 / 80`，且 `Title (Required to save)` | **待定** —— 标题是 writeup 的门面，必须在正文写完后最后定 |
| 2 | **Subtitle** | `0 / 140` | **待定** |
| 3 | **Card and Thumbnail Image** | `Dimensions for the image (560 x 280)` | **待定**（图必须用真品牌数据的脱敏版；视频里品牌名要打码，缩略图的规则按官方商标限制再确认一次） |
| 4 | **Submission Tracks** | `Select the track where you'd like your project to be judged in.` | **Open Track**（个人参赛、非在校生，University Track 不适用） |
| 5 | **Project Description** | `Explain what you built. A clear description helps judges and the community understand the value of your project.` 字数计数器 `0 Words` | **正文草稿**（≤2,000 词；表图 <10 个；附录不计入，帖 746425 逐字） |

`Finish submission checklist to enable Submit.` —— 5 项不填完，提交按钮不可用。

## 二、表单里另外几段原文带来的动作

| 表单原文 | 动作 |
| --- | --- |
| `Videos must be hosted on YouTube.`（Media gallery 段） | **2 分钟本人解说必须发到 YouTube**，本地录了不算。官方逐字，之前是按推断在准备。 |
| `Upload files to your Writeup (max. 100MB). For larger files, consider creating a Kaggle Dataset, Model, or link a GitHub repo.` | **公开 GitHub 仓库是官方点名的三种做法之一**——08 表 #13 / #25 的 Repository URL 由此有了官方依据，不再只是"我们想给评审看代码"。 |
| `Project links — Add a link` | 除了仓库，还可以单独挂公开 notebook 与站点/演示链接。 |
| `Opt in to DOI creation` | 可选。勾了比赛结束生成 DOI，方便别人引用我们的 writeup。**建议勾** —— 这是让这份审计被引用的唯一机制。 |
| `Writeup URL * kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/` | 提交时会把 writeup 固定在这个地址下。 |

## 三、待填项（对应 01/03 → 01/06）

| # | 待填 | 依赖谁 | 卡在哪 |
| --- | --- | --- | --- |
| 1 | Project Description 正文 | 我 | 12/21–12/22 的首次公开跑才有数字（`nfl/writeup/framing.md` 里标 `[FINAL]` 的全是它） |
| 2 | 公开 Notebook | 我 | 计划要求公开 notebook（Gate 2）；notebook 必须是**公开**的，官方逐字 `All notebooks submitted must be made public on or before the submission deadline` |
| 3 | 2 分钟解说 → YouTube | Eason 本人录 | 视频必须本人、非 AI 生成；品牌名打码；GLM key 未申请则 01:18–01:26 的 BYOK 实拍段演不了 |
| 4 | 缩略图 560×280 | 我 + Eason 出图 | 样例必须用真数据，不能像占位图 |
| 5 | Title / Subtitle | 我（正文定稿后） | Title ≤80、Subtitle ≤140 |
| 6 | GitHub 仓库 URL | Eason 授权后我建 | 官方点名的做法之一 |
| 7 | 提交轨道 | Eason | Open Track |

## 四、还没解决的一条

帖 767625 的参赛者说他的草稿里 Project Description **原本有**一段默认模板/大纲，删了找不回来。我们抓到的编辑器是空的（`0 Words`），所以**不知道那段模板长什么样**。

- **可能性一**：模板由服务端在**新建草稿时预填**。那我们保存草稿后就会看到它。
- **可能性二**：它是公开模板，那位参赛者只是没保存。

**为什么这件事值得花一次动作**：表单的 checklist 不查章节，所以模板**不是硬要求**；但一段官方默认结构会告诉我们评审期待 writeup 怎么组织，而我们的 framing（不可比 + 原因可枚举）能不能对上它，取决于那份结构。

**代价**：存草稿会占用一个 writeup 位，而且 **Title 是必填**（`Title (Required to save)`），所以建草稿 = 先占位标题。**这一步要 Eason 拍板**：建不建这个草稿。
