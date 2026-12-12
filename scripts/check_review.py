"""Offline structural checks for FTO Studio review.json. Python 3.9+."""
import argparse
import json
import re
from graphlib import TopologicalSorter, CycleError
from pathlib import Path


def require(test, message):
    if not test:
        raise ValueError(message)


def filled(v):
    return isinstance(v, str) and bool(v.strip())


def check(doc):
    require(isinstance(doc, dict) and filled(doc.get("project")), "缺少项目名称")
    nodes, history = doc.get("nodes"), doc.get("history")
    require(isinstance(nodes, list) and nodes and isinstance(history, list),
            "nodes 必须为非空数组，history 必须为数组")
    graph, warnings = {}, []
    for n in nodes:
        require(isinstance(n, dict) and all(filled(n.get(k)) for k in ("id", "title", "text", "type")),
                "节点缺少 id/title/text/type")
        key, deps = n["id"], n.get("deps")
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", key) and key not in graph, f"{key} 编号重复或非法")
        require(isinstance(deps, list) and all(filled(d) for d in deps) and len(set(deps)) == len(deps),
                f"{key} deps 必须为不重复的编号数组")
        graph[key] = deps
        if "chart" in n:
            c = n["chart"]
            require(isinstance(c, list) and len(c) == 6 and all(isinstance(v, str) for v in c),
                    f"{key} chart 须为六个字符串")
            if not all(map(filled, c)) or not deps:
                warnings.append(f"{key} 核对未填项及依据")
        elif n["type"] == "权项比对":
            warnings.append(f"{key} 缺少 chart")
        if "anchor" in n:
            a = n["anchor"]
            require(isinstance(a, dict) and filled(a.get("file")) and type(a.get("page")) is int
                    and 0 < a["page"] < 2**53, f"{key} PDF 定位无效")
    for key, deps in graph.items():
        for d in deps:
            require(d in graph, f"{key} 引用不存在的 {d}")
    try:
        order = list(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError(f"循环依赖 {exc.args[1]}") from exc
    approved = set()
    for i, event in enumerate(history, 1):
        require(isinstance(event, dict) and all(filled(event.get(k)) for k in ("id", "who", "time", "note"))
                and event["id"] in graph and event.get("action") in ("认可", "驳回", "补证", "修改", "重检"),
                f"历史记录 {i} 字段有误")
        key = event["id"]
        if event["action"] == "认可":
            require(approved.issuperset(graph[key]), f"历史记录 {i} 存在未认可的前提")
            approved.add(key)
        else:
            approved.discard(key)
            for k in order:
                if not approved.issuperset(graph[k]):
                    approved.discard(k)
    return warnings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        messages = check(json.loads(args.project.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for message in messages:
        print("提示", message)
    print("结构检查通过。仍需核对证据、实质判断与停止条件。")
