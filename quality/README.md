# FTO 独立质量测试

仅在 test/fto-quality 分支推送时触发。主分支变化不会自动同步。所有测试使用公开书目或虚构材料，勿将客户资料提交到此处。

## 样本 W01

[最高法知产法庭五周年案例](https://ipc.court.gov.cn/zh-cn/news/view-2784.html)披露了汽车雨刮器纠纷的涉案申请号。通过 [Google Patents](https://patents.google.com/patent/CN1982128B/zh) 核对目标授权号，并从其关联文献选取干扰项。15 条中国发明公开或授权记录仅使用标题，不评估专利效力，也不重演历史时点。检索问题不含目标编号。问题与答案文件分离，但样本设计者知道目标，答案可见，这只是可复现的回归测试，不能当成双盲实验或通用召回率。

1. 在仓库根目录运行 `python scripts/quality.py retrieve`，本地 BM25 按 questions.json 中的三组固定查询独立排序，写入 quality-output/rankings.json。
2. 另行运行 `python scripts/quality.py score`。此时才读取 answers.json。前五名首次命中须不迟于第 3 轮，未命中或超时返回非零。每轮最多保存 200 条。该阈值只用于回归，不是检索停止规则。
3. 查看 Actions 摘要和 14 天内的下载产物，或本地 summary.md 与 scores.json。首轮基准为第 8、9、2 名，前两轮未进前五。各轮是术语变化，不能算作独立检索机制或静默轮。
4. 增补案例时使用稳定 case ID、带来源的 JSONL 语料和预先固定的 K、截止轮次。先冻结检索结果，再揭示外部保管的答案，另建真正盲测集。不要基于结果修改当前样本的阈值来消除失败。

## 离线回归

```sh
python scripts/test_regression.py
python scripts/test_free_stack.py
python scripts/test_quality.py
python scripts/quality.py retrieve
python scripts/quality.py score
python -m pip install playwright python-docx
python -m playwright install chromium
python scripts/test_studio_p0.py
python scripts/test_studio_review.py
```

安装依赖需网络。测试不调用付费接口、LLM 或在线专利服务。停止条件采用原项目合成测试，未据此检验真实案件中的错误停止率。
## 追加实验：固定查询变体与等预算对照

W01 沿用 15 件雨刮器文献。N01 依据[最高法公开报道](https://ipc.court.gov.cn/zh-cn/news/view-264.html)和[涉案授权文献](https://patents.google.com/patent/CN100412788C/zh)，整理 14 件门户访问、重定向及邻近主题的标题。文献号及标题见 portal.jsonl。两组均有选样偏差，非历史全库、非真实盲测。

运行 `python scripts/experiment.py rank` 和 `python scripts/experiment.py evaluate`。前者只读取问题与语料，后者读取答案。CI 生成 variant-ranks.json、paths.csv、sensitivity.json 和 summary.md。每个样本 3 类词（A 日常用语、B 功能描述、C 专利术语）各 4 种，共 64 组，每组枚举六种顺序及 K=1/3/5/10。共 24 次底层检索，768 条顺序路径，3072 条评分记录。rank 或 first_hit 为 0 表示未返回或未进对应前 K。不是 3072 个独立试验。

### 固定 A → B → C，每轮前 5 条

|样本|第 1 轮首中|第 2 轮首中|第 3 轮首中|仍遗漏|
|---|---:|---:|---:|---:|
|雨刮器|16|0|12|36|
|门户访问|32|24|8|0|

固定检索结果时，重排只能改变首次命中的时点。三组词均审完后的并集与顺序无关。第 2 轮未找到目标不等于没有其他重要发现。

### 等预算复核

先按每轮固定 K 分配 6 个位置。再按各列表第 1 名、第 2 名依次轮流取文献，跳过重复，补足 6 件或穷尽列表。只在三种策略都凑足 6 件的共同路径中做配对比较。

|样本|可配对路径|一轮深查|两轮轮取|三轮轮取|
|---|---:|---:|---:|---:|
|雨刮器|384|160|64|96|
|门户访问|320|320|296|295|

门户访问有 64 条路径首轮不足 6 件。排除这些路径会偏向单轮，故同时报告不剔除结果：补位后一、二、三轮分别命中 320、344、348 条路径。不能据此断言哪种策略普遍更好。各轮只是标题词变化，不计为停止协议的独立检索轮次。

本地以 PYTHONHASHSEED=7、42、2026 重跑，paths.csv 哈希一致。重复运行用于验证确定性，不增加样本量。实验为描述性观察，不修改既有 W01 基准或生产停止条件。
