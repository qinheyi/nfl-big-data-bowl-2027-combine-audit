# NFL Big Data Bowl 2027 — 提交表单逐字记录（2026-12-14）

- 抓取时间: 2026-12-14 上午（CST）
- 来源: https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups → `New Writeup` → `Create Writeup` 表单
- 抓取方式: ego-browser（已登录 qinheyieason，读取渲染后 DOM innerText）
- 性质: **[V] 逐字原文**，未作改写。表单控件的提示语与小标题按出现顺序照抄。

**为什么取它**：计划 §15 的「仍未查」里有一条是「2027 提交表单字段（需登录）」，还有一条是「官方 Writeup 模板的必填章节清单」。登录状态下表单是能打开的，所以这两条都可以结。**本次抓取的触发点是另一位参赛者在讨论区 767625 发帖说，他不小心删掉了 Writeup 草稿里 Project Description 段的默认模板/大纲，找不回来了** —— 那条帖子本身不是官方口径，但它指出了默认模板确实存在。

---

## 1. 表单结构（逐字）

```
Create Writeup
Preview

Evaluation expectations: Please note that most hackathons will not provide individualized
feedback on submissions. Due to the volume of entries, it is not feasible for judges to
offer detailed, person[alised feedback]

Dismiss

Basic details

Title *
0 / 80

Writeup URL *
kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/   Edit

Subtitle
0 / 140

Card and Thumbnail Image
Dimensions for the image (560 x 280)

Submission Tracks *
Select the track where you'd like your project to be judged in. View tracks in the awards
section of the competition.

Media gallery
Add videos or photos

Videos, images, screenshots to tell the story of your project.
Videos must be hosted on YouTube.

Project Description

Explain what you built. A clear description helps judges and the community understand the
value of your project.

[markdown 工具条: undo / redo / format_size / format_bold / format_italic /
 format_strikethrough / insert_link / format_quote / code / format_list_numbered /
 format_list_bulleted / table_chart / insert_photo / smart_display / insert_emoticon / help]

0 Words

Attachments

Add links to code, demos and Kaggle files that will help judges understand your project.
You can also upload files like code or model weights that are part of your project.

Project links
Add a link

Files

Upload files to your Writeup (max. 100MB). For larger files, consider creating a Kaggle
Dataset, Model, or link a GitHub repo.

Upload Files

DOI Citation

Allow others to cite your submitted Writeup with a DOI (Digital Object Identifier).
When enabled, a DOI will be created after the competition ends.

Opt in to DOI creation

0/5

Submission Checklist

0 of 5 complete.

Complete all items to submit this writeup.

Basic Details
  Title (Required to save)
  Subtitle
  Card and Thumbnail Image
  Submission Tracks

Content
  Project Description

calendar_today

Deadline Jan 7 2027 7:59 AM GMT+8

info

Finish submission checklist to enable Submit.

Cancel
Save Draft
Submit
```

## 2. 这份记录关掉了什么

| 计划里的未解项 | 现在的答案 |
| --- | --- |
| 「2027 提交表单字段（需登录）」 | **已结。** 字段就是上面这五项：Title、Subtitle、Card and Thumbnail Image、Submission Tracks、Project Description。 |
| 「官方 Writeup 模板的必填章节清单」 | **部分已结。** 提交 checklist 只有 5 项、**没有**章节清单——表单不要求任何小标题。但**一位参赛者说草稿里原本有一段默认模板/大纲**（帖 767625），说明新建草稿时可能被服务端预填过一段结构。**我们抓到的编辑器里 Project Description 是空的（0 Words）**，所以我们看不到那段模板。**结论：模板不是提交的硬要求（checklist 不查），但知道它长什么样会让 writeup 更贴评审预期——这一条仍未解决。** |
| 「Videos must be hosted on YouTube」 | **官方逐字确认**了视频必须托管在 YouTube。我们此前是按推断在准备。 |
| 「link a GitHub repo」 | **官方逐字确认**：写附件那段的原话是 `Upload files to your Writeup (max. 100MB). For larger files, consider creating a Kaggle Dataset, Model, or link a GitHub repo.` —— **公开仓库是官方点名的三种做法之一**。08 表 #13 / #25 的 Repository URL 由此有了官方依据。 |

## 3. 从这份表单直接来的硬约束

1. **Title ≤ 80 字符**，且 **`Title (Required to save)`** —— 连存草稿都要先填标题。写完 writeup 后第一件事是先把标题定死。
2. **Subtitle ≤ 140 字符**。
3. **缩略图 560 × 280**（官方给了尺寸，不许自己猜）。
4. **Submission Tracks 必选**。只有 Open Track 对我们有效（个人参赛，非在校生）。
5. **Project Description 是唯一的正文入口**，markdown 编辑器，**有字数计数器**（表单显示 `0 Words`）。官方口径是正文 ≤2,000 词、表图 <10 个、**附录不计入**（帖 746425 逐字）。**注意：表单的字数计数器数的是整个编辑器内容，我们的附录若也写在同一个编辑器里，计数器会一起数。** 提交前要先确认附录是放在编辑器之外（Kaggle 的 Writeup 附件）还是里面。
6. **附件三选一或多项**：`Project links`（Add a link）、`Files`（上传，单文件 ≤100MB）、或 link 一个 GitHub repo。
7. **DOI 是可选项**，勾选后比赛结束才生成。
8. **提交按钮在 checklist 5/5 完成前不可用**（`Finish submission checklist to enable Submit.`）。

## 4. 一条还没解的

帖 767625 的那位参赛者说草稿里的 Project Description **原本有**默认模板/大纲，他删了之后找不回来。两种可能：模板由服务端在**新建草稿**时预填（我们抓的是尚未保存的编辑器，所以是空的），或者模板是公开模板、只是他没保存。**如果是前者，我们的草稿一保存就会带上它，写作前必须先读一遍再决定用不用。** 这一条只能靠我们自己建一个草稿来验证——但存草稿会占用提交名额位，且 **Title 是必填**，所以要不要建这个草稿是一个需要 Eason 拍板的动作（建了就等于占了一个 writeup 位）。
