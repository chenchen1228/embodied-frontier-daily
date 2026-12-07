# 具身智能前沿日报 · T3 Code → GitHub Pages 发布说明

公开站点地址：
- https://chenchen1228.github.io/embodied-frontier-daily/#daily

## 每日采编与核验规范（每天 08:30 Asia/Shanghai）

1. 先读取本地 `docs/data.json` 获取历史归档和信源名单，先执行 `git pull --rebase origin main`。
2. 优先最近 24 小时，必要时扩展至 48 小时；核查：
   - 公司官网公告（中国与海外：宇树、智元、银河通用、Figure、Physical Intelligence、Skild、1X、Boston Dynamics、Tesla Optimus、NVIDIA、Google DeepMind 等）
   - 论文研究：arXiv `cs.RO` / `cs.AI`、CoRL / OpenReview、高校实验室（Berkeley, Stanford, CMU, ETH, MIT, 清华, 北大, 上交等）
   - 人物观点：仅收录官方演讲、署名文章或可核验原始采访，必须核验日期、人物身份和可追溯原文。
3. 严格区分公司营销、作者自报与编辑推断；严格区分预印本与同行评审；打不开的信源列在 `notes`，绝不伪造；去重，旧内容标为“近期回顾”或“背景阅读”，无新增时明确写无新增，不凑数。每期目标 3–10 条，质量优先，可 0 条。
4. 字段格式：
   - 每期：`date`（北京时间 `YYYY-MM-DD`）、`checkedAt`（ISO 核验时间）、`headline`、`deck`、`notes`、`questions`（3 个本期观察问题字符串数组）、`items`。
   - 每条：`id`、`category`（`公司动态` / `论文研究` / `人物观点`）、`title`、`published`（源站日期 `YYYY-MM-DD`）、`source`、`url`（`https://`）、`summary`、`why`（以“编辑解读：”开头）、`limit`、`tags`（字符串数组）、`scope`（`近24小时` / `近48小时` / `近期回顾` / `背景阅读`）。
   - **论文研究**条目必须附带详细 `research` 对象：`problem`、`method`、`evidence`、`caveats`、`sourceUrl`、`sourceKind`、`reviewedAt`，可选 `metrics`（最多 8 项，每项 `label`/`value`/`note`）。每条解读约 400–700 字，分段清晰；先读正文方法/实验/局限，只能读摘要时 `sourceKind` 明确标“摘要级”且不得补造数字。
5. 发布命令：
   ```bash
   python3 publish_daily_issue.py --issue /tmp/embodied-YYYY-MM-DD.json --push
   ```
   日常只更新数据，不改页面代码；推送后确认 GitHub Actions 部署成功。

## Codex 历史会话归档
- `/Users/chen/Documents/Codex/t3-migrated/history-archives/03-embodied-frontier-daily-history.md`
