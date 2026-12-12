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