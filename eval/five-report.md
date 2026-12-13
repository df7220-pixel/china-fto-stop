# Lite+++ 术语扩展和结构关系抽象

[冻结规则](https://github.com/df7220-pixel/china-fto-stop/commit/08a487b7c82ba3b920c62260d5b14f4ccecd2eae) · [推理](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49142008638) · [20 件原文核验](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49142086437) · [逐案 CSV](five.csv) · [查询快照](five-results.json) · [产品描述](five-cards.json)

## 预设指标

|方法|前1/6/12命中数|实际不同查询数（组内）|输入/输出|模型与调度秒|搜索秒|合计秒|千 Token 前六命中|每额外查询净增|
|---|---|---:|---|---:|---:|---:|---:|---:|
|单查|1/2/3|20|1459/276|34.562|10.682|45.244|1.15|—|
|裸三查|1/4/4|49|4437/835|106.510|27.081|133.591|0.76|2/29|
|Lite++|1/3/3|60|1459/276|34.564|32.939|67.503|1.73|1/40|
|术语|1/2/2|60|1459/276|34.566|32.674|67.240|1.15|0/40|
|关系|1/2/4|60|1459/276|34.568|33.110|67.678|1.15|0/40|

单查及裸三查轮流，程序组首路保护四席后各补一个新号。统一轮流时前六依次 2、4、3、1、1。单查和程序组用相同首查推理。实际共生成 60 次、执行 155 次不同查询，相同检索词共享快照，重复路保留原位置。每案至多三路，实际有效数量不同。搜索限制 Google Patents CN 页面，每次按 URL 顺序至多十个公开号。三案并行，成本为归集的模型及检索调用秒数，不是五次独立的墙钟总时长。Qwen2.5 1.5B Instruct Q4_K_M 热机，单次最多48输出。未计外部搜索内部 Token、人工制卡、运行环境、事后读权项或报告生成。

## 命中名次与答案来源

空格表示返回窗口无该授权号。标 † 的案件未在所用材料中核到完整申请号，名称、申请人线索或号段用于匹配，读取到授权文本不能单独证明对应案件。剔除这九案后五组均为 1/11。仅去掉五件缺完整号码且未见可用号段的案件（1、3、11、14、20）时为 2、3、3、2、2 / 15。第 7 案对应多专利争议中的第一件。卡片包括当事人陈述和产品宣传，细节稀疏的材料也保留。模型不看答案和裁判文书，制卡者知情，无法排除预训练记忆。

|法院材料|授权号|单查|裸三查|Lite++|术语|关系|
|---|---|---:|---:|---:|---:|---:|
|[1 热像仪](https://ipc.court.gov.cn/zh-cn/news/view-5049.html)†|[CN103063314B](https://patents.google.com/patent/CN103063314B/zh)|8|15|20|20|17|
|[2 立体车位](https://ipc.court.gov.cn/zh-cn/news/view-1831.html)|[CN101878342B](https://patents.google.com/patent/CN101878342B/zh)||||||
|[3 关节护具](https://ipc.court.gov.cn/zh-cn/news/view-5520.html)†|[CN104117198B](https://patents.google.com/patent/CN104117198B/zh)||||||
|[4 电烤炉](https://ipc.court.gov.cn/zh-cn/news/view-20.html)|[CN101686777B](https://patents.google.com/patent/CN101686777B/zh)||||||
|[5 施工设备](https://ipc.court.gov.cn/zh-cn/news/view-4799.html)†|[CN1070563C](https://patents.google.com/patent/CN1070563C/zh)||||||
|[6 钢腹板](https://ipc.court.gov.cn/zh-cn/news/view-1633.html)|[CN103423580B](https://patents.google.com/patent/CN103423580B/zh)||||||
|[7 不锈钢](https://ipc.court.gov.cn/zh-cn/news/view-2995.html)|[CN1220842C](https://patents.google.com/patent/CN1220842C/zh)||||||
|[8 车把](https://ipc.court.gov.cn/zh-cn/news/view-2905.html)|[CN103359238B](https://patents.google.com/patent/CN103359238B/zh)||||||
|[9 发电机组](https://ipc.court.gov.cn/zh-cn/news/view-1816.html)|[CN105634021B](https://patents.google.com/patent/CN105634021B/zh)|1|1|1|1|1|
|[10 围栏](https://ipc.court.gov.cn/zh-cn/news/view-2708.html)†|[CN102493710B](https://patents.google.com/patent/CN102493710B/zh)|||6|||
|[11 铝箔](https://ipc.court.gov.cn/zh-cn/news/view-5487.html)†|[CN105086687B](https://patents.google.com/patent/CN105086687B/zh)||4||17|10|
|[12 膨胀螺栓](https://ipc.court.gov.cn/zh-cn/news/view-2032.html)†|[CN102758818B](https://patents.google.com/patent/CN102758818B/zh)|4|3|4|4|4|
|[13 牙刷消毒盒](https://ipc.court.gov.cn/zh-cn/news/view-4491.html)|[CN212593144U](https://patents.google.com/patent/CN212593144U/zh)||||||
|[14 信息平台](https://ipc.court.gov.cn/zh-cn/news/view-6339.html)†|[CN1953426B](https://patents.google.com/patent/CN1953426B/zh)||||||
|[15 智能插座](https://ipc.court.gov.cn/zh-cn/news/view-2107.html)|[CN205212089U](https://patents.google.com/patent/CN205212089U/zh)||||||
|[16 磁扣](https://ipc.court.gov.cn/zh-cn/news/view-5830.html)|[CN104853636B](https://patents.google.com/patent/CN104853636B/zh)||||||
|[17 信号检测设备](https://ipc.court.gov.cn/zh-cn/news/view-4575.html)†|[CN105744202B](https://patents.google.com/patent/CN105744202B/zh)||2|||11|
|[18 泥浆泵](https://ipc.court.gov.cn/zh-cn/news/view-6071.html)|[CN105697448B](https://patents.google.com/patent/CN105697448B/zh)||||||
|[19 半导体](https://ipc.court.gov.cn/zh-cn/news/view-5852.html)|[CN115663025B](https://patents.google.com/patent/CN115663025B/zh)||||||
|[20 号码牌](https://ipc.court.gov.cn/zh-cn/news/view-4152.html)†|[CN207503537U](https://patents.google.com/patent/CN207503537U/zh)||||||

## 失败与修订

第 10 案原有事实串保留网片、孔和凸起，Lite++ 的第三路排第一，最终第六。扩展为“插接 紧固”或“抵接 插接”后目标消失。第 11 和 17 案关系组分别排第 10 和 11。第 11 案实际来自退回产品和涂层词，不能归功于关系推断。热像仪的“存储卡”误触发卡合，发电机和电压误触发机械传动与抵接，缺乏检测数据被错当检测功能。

[semantic.py](../variants/china-fto-lite/scripts/semantic.py) 默认启用事后增加的语境排除和无匹配回退，仍为启发式扩展，仅作检索假设。原五组实验和评分脚本固定 frozen=True 复现初版。新的保护逻辑仅做单元测试，不能将原分数归给修订版。离线运行 python eval/test_semantic.py 和 python eval/score_five.py。下一轮需独立样本，验证按需追加查询，并优先保留原始关系和产品名。
