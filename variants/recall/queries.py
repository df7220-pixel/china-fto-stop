"""Only product facts and model-generated text are visible at this stage."""
def prepare(product,card,generate):
    context=card+'\n产品类别：'+product
    terms=generate(context,'先辨别技术领域和多义词，忽略未知项。把产品名改写为同行专利常用名称，另选两个关键部件。')
    enriched=context+'\n候选术语（只是假设）：'+terms[0]
    relation=generate(enriched,'保留最有区分力的具体部件，表达谁对谁做什么。仅有产品名称时用产品别名。')
    principle=generate(enriched,'提取物理原理或控制机制及其作用对象，避免泛词，信息不足则用产品用途。')
    return [terms,relation,principle]
