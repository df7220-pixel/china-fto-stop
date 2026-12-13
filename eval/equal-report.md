# Lite++ 二十案等查询预算对照

[预设](equal-protocol.md) · [模型记录](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49140186683) · [核验记录](https://github.com/df7220-pixel/china-fto-stop/actions/runs/49140508006) · [逐案 CSV](equal.csv) · [匿名卡](equal-cards.json) · [查询快照](equal-results.json)

## 设计

固定 Qwen2.5-1.5B-Instruct Q4_K_M，CPU 四线程，贪心，每次最多 48 输出 Token。每案每组计三次外部查询，最多十条 CN 公开号每查。裸模型依次生成名称、结构和功能查询。Lite+ 只使用首轮生成，人工标注原文产品名后由程序补查，采用 RRF60。Lite++ 共用 Lite+ 候选，[优先保留](../variants/china-fto-lite/scripts/protect.py)首路前四，其他两路各补一个未出现的候选，之后轮流取。统一用轮流排序复算，三组前六为 5、4、4。

共实际执行 60 次模型生成和 100 次网页搜索。三组共享首查，两个程序组共用额外两查。以下将共享成本分别计入各组，逐次相加，并非三次独立端到端运行。每两案并发，时间包含分词、推理、程序调度和搜索请求，不含人工制卡、安装、事后原文验证和外部搜索引擎内部 Token。裸组有三案生成重复查询，照常计费。Lite++ 的排序本地开销未单计。

|方案|Top1|Top6|Top12|输入|输出|模型及调度秒|搜索秒|合计秒|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|裸模型|1|5|5|4551|866|78.097|34.492|112.589|
|Lite+|1|3|4|1497|233|24.083|34.498|58.581|
|Lite++|1|4|4|1497|233|24.083|34.498|58.581|

四个首查命中全部保住，但程序补查并未额外找回前六目标。第 11 案从融合第 7 恢复到第 2。第 19 案只有裸组第二查找回授权号。两种方案间只有这一项前六结果不一致，无法证明总体优劣。第 8 案裸组第 13。以下为精确授权名次，空白表示没有出现在该组返回列表。

|序号及法院来源|授权文本|裸模型|Lite+|Lite++|
|---|---|---:|---:|---:|
|[1 机器狗](https://ipc.court.gov.cn/zh-cn/news/view-5721.html)|[CN106384471B](https://patents.google.com/patent/CN106384471B/zh)||||
|[2 背夹电池](https://ipc.court.gov.cn/zh-cn/news/view-6045.html)|[CN204118419U](https://patents.google.com/patent/CN204118419U/zh)||||
|[3 排水板](https://ipc.court.gov.cn/zh-cn/news/view-1527.html)|[CN102529087B](https://patents.google.com/patent/CN102529087B/zh)||||
|[4 同步整流](https://ipc.court.gov.cn/zh-cn/news/view-5905.html)|[CN107342691B](https://patents.google.com/patent/CN107342691B/zh)||||
|[5 电热水壶](https://ipc.court.gov.cn/zh-cn/news/view-1664.html)|[CN203493435U](https://patents.google.com/patent/CN203493435U/zh)||||
|[6 路由器](https://ipc.court.gov.cn/zh-cn/news/view-4567.html)|[CN103227729B](https://patents.google.com/patent/CN103227729B/zh)||||
|[7 地面清洁器](https://ipc.court.gov.cn/zh-cn/news/view-4664.html)|[CN100581433C](https://patents.google.com/patent/CN100581433C/zh)|2|1|2|
|[8 破碎斗](https://ipc.court.gov.cn/zh-cn/news/view-3184.html)|[CN100422450C](https://patents.google.com/patent/CN100422450C/zh)|13|||
|[9 水箱](https://ipc.court.gov.cn/zh-cn/news/view-1183.html)|[CN105585078B](https://patents.google.com/patent/CN105585078B/zh)|1|4|1|
|[10 烟囱](https://ipc.court.gov.cn/zh-cn/news/view-4788.html)|[CN101806162B](https://patents.google.com/patent/CN101806162B/zh)||||
|[11 模具](https://ipc.court.gov.cn/zh-cn/news/view-2953.html)|[CN104942166B](https://patents.google.com/patent/CN104942166B/zh)|2|7|2|
|[12 手机](https://ipc.court.gov.cn/zh-cn/news/view-1810.html)|[CN1104799C](https://patents.google.com/patent/CN1104799C/zh)||||
|[13 键盘](https://ipc.court.gov.cn/zh-cn/news/view-3023.html)|[CN204441139U](https://patents.google.com/patent/CN204441139U/zh)||||
|[14 充电宝](https://ipc.court.gov.cn/zh-cn/news/view-644.html)|[CN205178546U](https://patents.google.com/patent/CN205178546U/zh)||||
|[15 触摸屏](https://ipc.court.gov.cn/zh-cn/news/view-1706.html)|[CN102339168B](https://patents.google.com/patent/CN102339168B/zh)||||
|[16 塑料造粒机](https://ipc.court.gov.cn/zh-cn/news/view-4833.html)|[CN104044223B](https://patents.google.com/patent/CN104044223B/zh)||||
|[17 预冷机](https://ipc.court.gov.cn/zh-cn/news/view-3675.html)|[CN213713709U](https://patents.google.com/patent/CN213713709U/zh)|3|2|2|
|[18 超声](https://ipc.court.gov.cn/zh-cn/news/view-271.html)|[CN1174246C](https://patents.google.com/patent/CN1174246C/zh)||||
|[19 制冷系统](https://ipc.court.gov.cn/zh-cn/news/view-4572.html)|[CN103743142B](https://patents.google.com/patent/CN103743142B/zh)|4|||
|[20 移动终端](https://ipc.court.gov.cn/zh-cn/news/view-2949.html)|[CN1191696C](https://patents.google.com/patent/CN1191696C/zh)||||

## 限制和下一步

第 3、6、19 案另见 [公开文本一](https://patents.google.com/patent/CN102529087A/zh)、[公开文本二](https://patents.google.com/patent/CN103227729A/zh)、[公开文本三](https://patents.google.com/patent/CN103743142A/zh)。仅将这三项同申请公开版视作召回且不重排，前六为 7、6、7。这是事后敏感性分析，不能用公开版代替授权权项。

20 份法院材料的被诉产品信息不均，第 16、17 案几乎只有用途，第 8 案存在宣传材料与专利说明书重合风险。出题者知道答案，模型只有描述及通用指令，不能排除预训练记忆。没有测试法律判断。下轮优先测产品名保留与技术同义词补查，增加只做一次查询的基准；不要只因为前六未命中就认定低风险。运行 python eval/score_equal.py 复核。
