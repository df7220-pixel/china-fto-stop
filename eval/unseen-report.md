# 四案配对盲测 01

[预注册提交](https://github.com/df7220-pixel/china-fto-stop/commit/941105d4a6c1cc94d1238f62d04fb244242e8f74) · [模型运行](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49117167753) · [原文核验](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49117394856) · [完整记录](unseen-results.json) · [表格](unseen.csv)

## 主结果

|组|Top1|Top6|Top12|输入|输出|总 Token|模型秒|检索秒|合计秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|裸模型|1/4|2/4|2/4|400|59|459|5.183|2.817|8.000|
|Skill|0/4|0/4|0/4|4784|84|4868|49.714|1.917|51.631|

|法院案源|目标授权号|裸模型排名|Skill 排名|
|---|---|---:|---:|
|[工程铲斗](https://ipc.court.gov.cn/zh-cn/news/view-4535.html)|[CN101798824B](https://patents.google.com/patent/CN101798824B/zh)|未命中|未命中|
|[网线插头](https://ipc.court.gov.cn/zh-cn/news/view-1975.html)|[CN206834412U](https://patents.google.com/patent/CN206834412U/zh)|2|未命中|
|[包装机](https://ipc.court.gov.cn/zh-cn/news/view-4662.html)|[CN103786922B](https://patents.google.com/patent/CN103786922B/zh)|1|未命中|
|[折叠风扇](https://ipc.court.gov.cn/zh-cn/news/view-4455.html)|[CN110486600B](https://patents.google.com/patent/CN110486600B/zh)|未命中|未命中|

铲斗的 Skill 第一名 CN101798824A 对应同一申请，读取到 3 项，授权版 2 项。只把此项按同申请计入时该组为 1/4，保持主指标不变。折叠风扇按裁判文书申请号可见部分匹配，排除同名分案。产品卡为案件事实摘要，含当事人对结构的陈述，不代表法律认定。无法核实对应授权号或没有被诉产品结构描述的案件在运行前排除。

## 方法和成本

Qwen2.5-1.5B-Instruct Q4_K_M，llama-cpp-python 0.3.38，CPU 四线程。模型无工具，输入只有产品卡和组内指令。出题者知道答案，无法排除模型训练记忆。小样本只作诊断。两组均未对输出做语义修补。首版工作流安装命令的 YAML 解析错误在模型执行前修复。未更改预注册策略。

取前三个非空行，删除序号、清理标点并去重。每行一次网页检索，前缀 site:patents.google.com/patent/CN，每次上限 10 个不同 CN 结果，按返回文本 URL 顺序。裸组实际 6 次，Skill 4 次。Skill 的“无新增”被按字面查询一次，耗时 0.484 秒，未命中。引擎 usage 实报生成阶段用量。模型热机后按调用计时，含分词。搜索为顺序外部请求墙钟时间，有缓存和网络波动，未包含外部引擎内部 Token。合计只加两个阶段，不含人工制卡、部署、批次等待、评分或答案原文复核。没有模型阅读权项或作侵权判断。

## 可复核的失败

八次输出只有裸组铲斗给出三行。其他七次各只有一行，无法依靠多路融合改善。两组统一改用轮流或统一融合，得分不变。Skill 在插头首轮就输出“无新增”，包装机组丢失产品名称。多出的 4409 Token 有 4384 来自输入。该实验无法分离主说明、查询阶段说明、附加关系提示的单独作用。

下一版单独测短首轮提示，把产品名设为保留字段；三路查询由程序分开生成；只有已经检索过才允许“无新增”。这四案今后只用于回归。复算命令为 python eval/score_unseen.py，读取存档即可，不重跑实时搜索。
