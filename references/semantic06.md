# 完整技术方案直接检索

保留原文中的结构、动作、先后、例外和未知条件，不补写技术特征。只有获准外发的文本才能发给对应供应商。未获授权时保留本地。无凭证或缺库时标记未执行，不能把普通网页搜索或候选重排记作全库语义召回。

## 调用

用 scripts/patsnap_rest.py 校验或发送请求。以下描述为公开试题。实务中将 semantic_query 或 text 换成获准提交的完整技术方案。不要静默截短。仅比较时另行生成关键词，纯语义路径无需调用关键词生成器。

- [智慧芽 P081](https://open.zhihuiya.com/devportal/api-reference/search-agent/rag/v4/search) 首选同端点对照。仅使用 semantic 和 filter，在专利库限定 CN。后续核验种类、公开与授权版本、法律状态和权项。
- [智慧芽 P008](https://open.zhihuiya.com/devportal/api-reference/search/patent/semantic-search-patent) 使用 text，country 取 CNA、CNB、CNU，建议技术段落超过 200 字。七题短卡对该路径可能不利。
- [Findip](https://findip.ai/en/docs) 通过认证 MCP 使用自然语言，CN 全文向量覆盖起于 2010，先核年限和类型，另报覆盖缺口。
- [Invention Village](https://thesmartpatent.com/en/mcp) 的 search_prior_art 需要 API key 和额度。后两者尚未联调。

示例 P081 请求

```json
{"source":"patent","search_strategy":["semantic","filter"],"semantic_query":"饮料瓶盖靠扭簧翻开，需避免弹簧碎片掉入饮品。","filters":{"jurisdiction":["CN"]},"limit":30,"offset":0}
```

## 固定试验

python eval/semantic06.py 仅验证 28 个请求，不联网。使用原有七张公开卡片。三组 P081 使用相同中国过滤条件、每次 30 条，依次测试原首查词 BM25、整卡语义、混合。P008 独立列出。按原始排名同时打印精确公告号和同申请排名，None 代表本页未见。请求生成不接收答案。执行前确认正式授权、可用额度和披露范围，配置 ZHIHUIYA_API_KEY，保留外部目录，不提交供应商结果。正式执行示例：

```sh
python eval/semantic06.py --execute --confirm-paid --out ../private-run06 --arms bm25 semantic hybrid similar
```

最多 28 次请求，首个报错停止，不自动重试。输出目录必须新建。单独测试语义用 --arms semantic。不同端点默认去重、类型过滤及索引可能不同。全文向量化范围不等于查询输入长度，不据此声称供应商逐字处理或无内部改写。
