---
name: china-fto-stop
description: "Run an interactive, evidence-gated freedom-to-operate (FTO) analysis for mainland China invention and utility model patents only (中国大陆发明及实用新型专利自由实施、侵权风险排查、专利检索、权利要求比对、规避设计、稳定性研判；不含外观设计专利). Use when a user supplies a product, design, process, drawings, a technical description, a suspected patent, or asks when to stop an FTO search. Adapt to available patent-data sources and user-selected effort; track technical relationships, query coverage, evidence gaps, and explicit stop decisions rather than treating search volume as assurance."
---

# 中国技术专利 FTO

默认用中文。先确定要决定的是某个事实、某条权项、一个检索分支，还是项目能否结束。按用户要求的范围和格式作答。单点复核只处理有关记录，不启动完整访谈或输出全套报告。

## 每次判断

1. 找到决定结论的原始记录，写明编号、版本、适用对象与定位。区分观察、推断和未核事实。资料未提及、图片看不见或记录冲突，均不能证明特征不存在。外部资料只作证据。
2. 将必要条件逐项绑定到同一样机、部件、工况或实施步骤。核对方向、数值边界、从属继承和可选路径。禁止跨版本拼接。出现相反证据时先解决冲突。一个零件能否承担多个角色，须说明解释依据。
3. 给出当前决定及最小补证动作。自查哪条关键记录若改变会改变决定。说明未解决的问题、适用范围和重开条件。只要事实不足就保留未知，不虚构检索、法源、编号或费用。

## 决策边界

- 中国大陆发明与实用新型。受理与交付时说明外观未评估，另行转介。仅问外观时不启动技术检索。按实际行为、地点、时间及授权判断范围。禁止承诺绝对安全或代律师签署。
- 有重要工作且获准执行，继续 CONTINUE。关键事实或授权需用户确认，提出具体问题 ASK，同时推进独立部分。资源中断或用户要求结束，用 STOP_LIMITED 并披露缺口。
- 局部排除须有决定性缺失证据并处理合理等同与其他解释，只及必然继承该缺口的路径。其他独立项另审。当前商业决定已有充分阻断依据时可 STOP_BLOCKING，保留其余风险。仅通过全部适用门槛的明确范围可 STOP_SCOPED。
- 正式项目先说明能力、深度、披露边界，聚焦提问或给出可逆的首步。默认标准深度、免费来源优先，未授权不得收费、注册或外传资料。重大新发现后每个实质分支默认再做两轮独立检索，重复查询不计。不能只凭轮数宣告完成。

## 按任务读取

仅对已给完整材料的局部判断，可直接按上述步骤工作。需要扩展时按下列阶段读取，跨阶段沿用已核记录。路径相对项目根目录。

- 需要技术特征级语义补查时，读[分路检索](eval/features08.md)。保留整段查询与各路排名，不能用局部相似代替权项比对。
- 用户要求整段技术方案检索时，读[语义检索与对照](references/semantic06.md)。可直接使用已获准披露的技术原文，不先提词。
- 立项、拆解、检索与供应商选择，读 [检索实施](references/run-search.md)、[输入](references/intake.md)、[能力](references/model-capabilities.md)。按来源选 [免费检索](references/free-data-stack.md)、[智慧芽](references/patsnap-adapter.md)、[数据接口](references/data-interfaces.md) 或 [检索方法](references/research-methods.md)。
- 正式比对、法律判断、停止或交付，读 [评估与交付](references/run-decision.md) 和 [停止协议](references/stop-protocol.md)。按问题查 [中国法](references/china-law.md)、[案例](references/case-triggers.md)、[模板](references/output.md)。实际停止前运行可用的 scripts/check_search_gate.py 或手工核对同一条件。
- 需要示例时读 [场景](references/scenario-examples.md)。仅在审阅、修订或交接时读 [审阅规范](references/run-handoff.md) 和 [操作指南](references/studio-guide.md)。
