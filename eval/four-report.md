# Lite+ 新案四组盲测

[冻结版本](https://github.com/df7220-pixel/china-fto-stop/commit/b38468c8c917903f2e65eac136a71ddbfb8ece52) · [模型运行](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49118757327) · [脱敏卡片](four-cards.json) · [逐案表](four.csv) · [完整记录](four-results.json)

## 实现和口径

[调度器](../variants/china-fto-lite/scripts/dispatch.py) 的 schedule(card, product, raw) 接收产品描述、人工从原文摘取的产品名称及一次模型输出。生成首条有效模型查询、产品名加其余分句、产品名加最长独立分句。去重后不足三条才回退至其他分句或产品名。检索端依次发出查询，按 [RRF60](relations.py) 汇总。无须再次调用模型。只有 Lite 和 Lite+ 使用人工摘取的字段。

同一 Qwen2.5-1.5B-Instruct Q4_K_M，四线程热机，逐案轮换，清上下文，贪心生成上限 128。模型仅接触本组指令和产品描述，出题者知道答案，不排除训练记忆。四案未经前轮调参。按 site:patents.google.com/patent/CN 检索，每查上限十个不同公开号，最多三查。采集环境中途重置，从模型日志恢复后完整采集一轮，只计这轮可核验的调用。模型时间包括分词，搜索时间为外部请求墙钟时间；不计部署、制卡、调度环境恢复、外部引擎内部 Token 和事后原文核验。

|组别|Top1|Top6|Top12|输入|输出|总Token|模型秒|查询数|搜索秒|总秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|裸模型|0|1|1|396|57|453|7.413|4|1.610|9.023|
|原版|1|2|2|4780|85|4865|71.675|4|1.497|73.172|
|Lite|0|1|1|548|182|730|13.971|4|1.927|15.898|
|Lite+|0|1|2|396|57|453|7.453|12|4.869|12.322|

## 授权公告号名次

|案源|授权号|裸模型|原版|Lite|Lite+|
|---|---|---:|---:|---:|---:|
|[三明治机](https://ipc.court.gov.cn/zh-cn/news/view-2292.html)|[CN204379027U](https://patents.google.com/patent/CN204379027U/zh)|—|—|—|—|
|[带灯吊扇](https://ipc.court.gov.cn/zh-cn/news/view-2748.html)|[CN101258366B](https://patents.google.com/patent/CN101258366B/zh)|—|—|—|—|
|[旋转补偿器](https://ipc.court.gov.cn/zh-cn/news/view-1828.html)|[CN100343572C](https://patents.google.com/patent/CN100343572C/zh)|5|3|5|7|
|[止血夹](https://ipc.court.gov.cn/zh-cn/news/view-1807.html)|[CN103989500B](https://patents.google.com/patent/CN103989500B/zh)|—|1|—|2|

横线为未进入返回列表。裸模型和 Lite+ 原始输出及首查返回公开号顺序逐案一致。补偿器只在首路第 5，融合第 7；止血夹新增两路分别第 3 和第 2，融合第 2。另用轮流去重，Lite+ 两案分别第 6 和第 5，其他三组无变化。这是同一快照的敏感性分析，不能替换主结果。建议下一批预先指定轮流排序并设置相等的实际查询数对照。

运行 python eval/test_four.py 和 python eval/score_four.py 复算。[fourarm] 提交触发模型生成，[verify-four] 核对原文，重新采集网页需独立执行。