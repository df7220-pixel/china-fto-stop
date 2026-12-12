# China FTO · When to Stop

**独立测试分支** · [测试说明与样本范围](quality/README.md) · [自动运行记录](https://github.com/df7220-pixel/china-fto-stop/actions?query=branch%3Atest%2Ffto-quality)

**面向中国大陆发明与实用新型专利的、人机协同的 FTO 工作 Skill。**

English: [Overview](README.en.md) · [Skill instructions](SKILL.md)

FTO（Freedom to Operate，自由实施分析）的关键不只是找到多少专利，而是知道何时有足够证据停止、何时必须追问、何时应当继续检索。本项目提供一套数据源无关、证据驱动、可调整的工作流程；不是专利数据库，也不保证绝对不侵权。

## FTO Studio 2.4 · 律师复核与 Word 交付

[下载项目 ZIP](https://github.com/df7220-pixel/china-fto-stop/archive/refs/heads/main.zip) · [五图操作说明](references/review-guide.md) · [回归测试](scripts/test_studio_review.py)

在工作台选择争议节点 A1，进入「律师工作区」。可直接在本地浏览器完成以下工作：

| 工作 | 操作与结果 |
|---|---|
| 权利人视角 | 由 Agent 或律师准备反方论证，逐项核查原文、回应及可能推翻结论的事实 |
| 新旧版本 | 比较两份 JSON，识别节点与权项变化，登记后重审依赖项 |
| 协同签核 | 合并同一版本的独立意见，初审和复核分人进行。保留冲突，正文修改使旧签核失效 |
| Word 交付 | 导出全量可编辑 DOCX 内部稿，含对照表、争议、差异、抽查和复核记录 |

![反方论证](references/images/review-1.png)

![多人意见冲突](references/images/review-4.png)

协作通过本地文件交接完成。SHA-256 核对正文一致性，无法认证签核人身份。请归档原始意见，按机构程序定稿。完整演示共 20 张图，另见下方原文阅读与基础审阅指南。

## 原文、图纸与抽查

[新增五图指南](references/p0-guide.md) · [本地启动器](scripts/fto_studio.py) · [浏览器测试](scripts/test_studio_p0.py)

- **专利原文**：按 CN 号获取第三方公开文本，按权项、段号或关键词定位，绑定后切换特征可回跳。
- **图纸标注**：从 Claim Chart 框选产品部位，从图中反查判断，按文件名和内容摘要隔离图纸版本。
- **排除抽查**：重要候选全选，普通候选按种子抽样。记录维持或重新纳入的理由，导出批次，联动下游重审。

![图纸与特征双向定位](references/images/p0-3.png)

直接打开 HTML 可离线审阅。要在界面内按号获取公开文本，请下载整个项目，在根目录运行：

```sh
python -m pip install requests beautifulsoup4
python scripts/fto_studio.py
```

仅在允许向 Google Patents 披露号码时使用在线获取。第三方提取可能缺失内容，需核对官方原件。抽查不替代逐项审查。

## 人工复核与交接

[下载离线 HTML](https://raw.githubusercontent.com/df7220-pixel/china-fto-stop/main/assets/FTO-Studio.html)（另存为 HTML） · [10 张实机图解](references/studio-guide.md) · [项目结构检查](scripts/check_review.py)

![逐特征比对与专利原文联动](references/images/studio-2.png)

**先试一个问题**：如果拆解证据 E1 用错了样机，哪些判断要重做？打开内置示例，选 E1 → 变更影响。可以看到 7 个受影响节点，以及它们与 E1 的关系。再点「补证」记录异议，独立权8保留原状态。

![E1 的变更影响预览](references/images/studio-4.png)

| 审阅任务 | 工具 |
|---|---|
| 逐项核对专利 | Claim Chart、全文精确匹配、PDF 页码绑定、分项编辑 |
| 找到待处理项 | 缺口清单、变更影响、下一项可审 |
| 团队交接 | 复核历史、项目 JSON、筛选后 CSV、打印及 Markdown 摘要 |
| 导入前检查 | Python 3.9+ 可运行 `python scripts/check_review.py review.json`，检查引用、循环及复核顺序 |

![审阅工具栏](references/images/studio-8.png)

## 核心功能

- 技术特征及协同关系建模；保留必要的组合、子系统和独立部件检索路径。
- 根据候选权利要求动态追问产品的结构、工艺、参数及实现细节。
- 中国发明与实用新型专利的全面覆盖、等同原则、授权版本和法律状态核验。
- 免费数据优先；可选智慧芽接口；支持本地检索、文件导入及人工核验。
- 明确区分范围内停止（STOP_SCOPED）、阻断性停止（STOP_BLOCKING）、受限停止（STOP_LIMITED）、追问（ASK）、继续（CONTINUE）。

**外观设计专利（含局部外观设计）不属于本项目范围**；建议另行以真实授权图样、多视图图像检索及法律标准核验。技术附图仍可用于发明、实用新型比对。

## 快速开始

将本仓库完整放入支持 Agent Skills 的客户端的技能目录（目录命名为 `china-fto-stop`），或让能读取文件的 Agent 阅读 [SKILL.md](SKILL.md) 与所引用的资料；无需绑定某个特定 Harness。各客户端技能目录和加载方式可能不同，请遵循客户端文档。

例如，支持自定义技能的本地客户端可先克隆仓库，按其说明加载：
```bash
git clone https://github.com/df7220-pixel/china-fto-stop.git
```

然后对 Agent 提出：

> 请使用 China FTO · When to Stop 对我的阀门产品进行中国大陆技术专利 FTO 初筛。优先免费数据，未经我允许不得向外部接口传输未公开技术方案。请先问我最影响检索的几个问题，并在每轮检索后说明下一步及停止条件。

没有检索工具时，仍可由 Agent 生成检索式、整理用户上传/导出的结果及进行条件化比对，但必须注明未执行的检索与证据不足，不能视为完成全面检索。

### 离线审阅与专利原文

下载 [FTO-Studio.html](assets/FTO-Studio.html) 后在桌面浏览器打开。默认展示虚构案例。可向 Agent 提出：

> 请按 SKILL.md 第 8 节，逐特征生成 review.json，列明每项判断的直接依据、反方意见、证据缺口和重审条件。

1. 在“导入项目”中选择 JSON。点击 Claim Chart 的特征行，核对下方依据和复核历史。
2. 打开“专利原文”，选择本地 PDF，按文件实际页序定位并绑定。跳页依赖浏览器，请核对版本和实际页码。也可粘贴全文，按原文精确匹配。扫描件需先 OCR。
3. 记录异议或修改后检查下游重审项。对照行与原判断需人工核对。认可不等于排除风险，停止条件仍按原协议审查。
4. 关闭前保存项目。JSON 含批注、文件名和项目数据，不嵌入 PDF 或粘贴的全文。重新打开需重选文件。审阅记录可编辑，不具备签名防篡改功能。请勿上传真实项目到本仓库。

### 执行条件

| 能力 | 是否必须 |
|---|---|
| 具有文本理解、推理与交互能力的模型 | 是 |
| 文件读取或可粘贴文档正文 | 实务分析需要 |
| 网络、专利数据库或本地专利语料 | 实际检索需要至少一种 |
| Python 3 | 可选，使用附带脚本时需要 |
| 图像/视觉/OCR | 仅当附图、照片或扫描件决定关键技术事实时需要；精确尺寸、测量另需可靠工程证据 |
| 付费专利接口 | 否 |
| 本地向量模型 | 否，语义增强路径可选 |

详见 [模型能力](references/model-capabilities.md)、[输入与追问](references/intake.md)、[交互示例](references/scenario-examples.md)。

## 免费数据运行模式

| 模式 | 数据与能力 | 约束 |
|---|---|---|
| F0 | CNIPA 官方检索、Google Patents、Espacenet | 免费网页/注册；人工或授权导出 |
| F1 | EPO OPS REST API | 注册 OAuth，当前每周 4 GB 免费额度；不提供中国结构化权利要求 |
| F2 | BigQuery 公共专利元数据 | 免费额度内使用；先 dry-run、核实配额和数据更新；公开数据字典仅承诺美国权利要求全文 |
| F3 | 已合法获得的本地数据、BM25、可选 BGE-M3 | 不要求外部 API；覆盖取决于本地语料 |
| F4 | 上述数据组合 | 推荐；中国授权原文、状态最终核验不可省略 |

查看 [免费接口与配置](references/free-data-stack.md)、[全部数据接口](references/data-interfaces.md)、[可选智慧芽适配器](references/patsnap-adapter.md)。配额、许可和覆盖范围须在实际运行时核实。免费替代仅指功能路径，不宣称商用数据库的召回率和数据完整性已经等价。

## 本地演示

以下使用纯虚构数据，不需要网络和密钥；在仓库根目录执行。
```bash
python scripts/free_patent_search.py search assets/free-stack/synthetic.jsonl --query "压力检测部驱动连杆"
python scripts/free_patent_search.py detail assets/free-stack/synthetic.jsonl SYNTH-CN-U1
python scripts/epo_ops.py search --query "pn=CN AND ti=valve"
```
最后一条默认 dry run，不会调用接口。实际使用 OPS 需通过环境变量安全配置凭证，核实授权及免费额度。不要把客户技术方案、专利数据批量文件或 API Key 提交到仓库。

### 互动示例（虚构）

- 用户：阀门具有压力检测部和连杆。
- Agent：候选权利要求要求检测部驱动连杆移动。是直接驱动、通过控制器/执行器间接驱动，还是检测部不参与驱动？
- 用户：通过控制器间接驱动。
- Agent：将该关系记录为证据待核，进一步追问具体结构，并扩展检索；不能仅因为连接形式不同认定不存在侵权。
- 当关键权利要求、状态和覆盖审计尚未补齐时，标记 STOP_LIMITED 或继续，不因样例排名结束而认定低风险。

## 目录

- [SKILL.md](SKILL.md)：主流程、权限及停止判断
- [references/](references/)：中国法律、案例触发器、研究方法、接口、输出和测试示例
- [scripts/](scripts/)：免费及可选商业适配器、本地重排序、停止门槛结构检查
- [assets/](assets/)：离线工作台、虚构记录及 SQL 模板

## 测试与局限

```bash
python scripts/test_regression.py
python scripts/test_free_stack.py
```
当前 36 项离线结构/合成测试；未进行真实 API 凭证在线联调，也未建立与商业数据库的准确率对照基准。没有附带真实专利语料或 API 密钥。本项目仅为技术与法律研究辅助工具，不能替代律师/专利专业人员对具体事实、管辖、原始授权文本、法律状态及侵权风险作出的独立核验和专业意见。

## 反馈

欢迎通过 Issues 报告错误、提出检索接口适配建议，或提供可公开、脱敏且可复现的测试案例。请勿提交客户秘密、未公开发明、账号凭证或受限数据库原文。

## 许可证

本项目自有代码及文档采用 [MIT License](LICENSE)。外部数据、专利文献、第三方接口及模型仍受其各自许可约束；MIT 不授予第三方数据库的访问、复制或再分发权利。
