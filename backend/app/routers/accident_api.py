"""交通事故辅助研判专用API：相似案例检索、线索链提取、处罚计算、统计看板等。"""
from __future__ import annotations

from fastapi import APIRouter, Query
from app.store import store
from app.triage_feature import SAMPLES, predict_liability, extract_clues, calculate_penalty

router = APIRouter(prefix="/api/accident", tags=["事故研判"])


@router.get("/liability/analyze")
def analyze_liability(accident_desc: str = Query(..., min_length=2)):
    """事故责任预测分析"""
    from app.triage_feature import classify
    base = [(k, s) for k, samples in SAMPLES.items() for s in samples]
    label, score, source = classify(accident_desc, base)
    liability = predict_liability(accident_desc, label, score)
    clues = extract_clues(accident_desc)
    penalty = calculate_penalty(label, liability)
    return {
        "accident_desc": accident_desc,
        "matched_law": label,
        "confidence": score,
        "matched_example": source,
        "need_review": score < 0.15,
        "liability": liability,
        "clues": clues,
        "clues_count": len(clues),
        "penalty": penalty,
    }


@router.get("/dashboard/summary")
def dashboard_summary():
    """事故研判数据统计看板"""
    accident_rows = store.rows("accident")
    match_rows = store.rows("match")
    review_rows = store.rows("review")
    penalty_rows = store.rows("penalty")
    settle_rows = store.rows("settle")

    # 事故类型分布
    type_counts = {}
    for row in accident_rows:
        at = row.get("事故类型", "未知")
        type_counts[at] = type_counts.get(at, 0) + 1

    # 法规匹配分布
    law_counts = {}
    for row in match_rows:
        law = row.get("匹配法规", "未匹配")
        if law:
            law_counts[law] = law_counts.get(law, 0) + 1

    # 研判状态
    review_pending = sum(1 for r in review_rows if r.get("pending"))

    return {
        "total_accidents": len(accident_rows),
        "total_matches": len(match_rows),
        "total_reviews": len(review_rows),
        "total_penalties": len(penalty_rows),
        "total_settlements": len(settle_rows),
        "accident_type_distribution": type_counts,
        "law_match_distribution": law_counts,
        "pending_reviews": review_pending,
        "model_labels": list(SAMPLES.keys()),
    }


@router.get("/timeline/train-records")
def train_timeline():
    """模型训练记录时间线"""
    train_rows = sorted(
        store.rows("train"),
        key=lambda r: r.get("训练日期", ""),
        reverse=True,
    )
    return {
        "records": [
            {
                "id": r.get("训练编号", ""),
                "date": r.get("训练日期", ""),
                "accuracy": r.get("准确率", ""),
                "samples": r.get("训练样本", ""),
                "deploy": r.get("部署状态", ""),
                "operator": r.get("操作人", ""),
            }
            for r in train_rows
        ]
    }


@router.get("/timeline/settlement-records")
def settlement_timeline():
    """调解记录时间线"""
    settle_rows = sorted(
        store.rows("settle"),
        key=lambda r: r.get("调解日期", ""),
        reverse=True,
    )
    return {
        "records": [
            {
                "id": r.get("id", ""),
                "case_id": r.get("案件编号", ""),
                "date": r.get("调解日期", ""),
                "parties": r.get("参与方", ""),
                "result": r.get("调解结果", ""),
                "mediator": r.get("调解人", ""),
                "case_status": r.get("结案状态", ""),
            }
            for r in settle_rows
        ]
    }


@router.get("/clue-chain/{case_id}")
def clue_chain(case_id: str):
    """线索链可视化数据：按案件编号提取关联线索"""
    clue_rows = store.rows("clue")
    evidence_rows = store.rows("evidence")

    # 筛选属于该案件的线索
    case_clues = [
        r for r in clue_rows
        if r.get("案件编号", "") == case_id
    ]
    case_clues.sort(key=lambda x: x.get("关联度", 0), reverse=True)

    # 构建线索-证据关联
    nodes = []
    edges = []
    node_id = 0

    # 案件节点
    nodes.append({"id": "case", "label": f"案件 {case_id}", "type": "case", "key": True})

    for clue in case_clues:
        cid = f"clue-{clue.get('id', node_id)}"
        nodes.append({
            "id": cid,
            "label": clue.get("线索内容", "")[:50] + "...",
            "type": "clue",
            "is_key": clue.get("是否关键") == "是",
            "relevance": clue.get("关联度", 0),
        })
        edges.append({
            "from": "case",
            "to": cid,
            "label": f"关联度: {clue.get('关联度', 0)}"
        })

        # 关联证据
        evidence_id = clue.get("来源证据", "")
        if evidence_id:
            eid = f"ev-{evidence_id}"
            if not any(n["id"] == eid for n in nodes):
                nodes.append({"id": eid, "label": evidence_id, "type": "evidence"})
            edges.append({"from": eid, "to": cid, "label": "来源"})

    return {"nodes": nodes, "edges": edges, "clue_count": len(case_clues)}


@router.get("/penalty/calculate")
def penalty_calculate(case_id: str = Query(...)):
    """处罚计算：根据案件匹配的法规计算处罚建议"""
    match_rows = store.rows("match")
    penalty_rows = store.rows("penalty")

    case_match = next(
        (r for r in match_rows if r.get("案件编号") == case_id),
        None,
    )
    case_penalty = next(
        (r for r in penalty_rows if r.get("案件编号") == case_id),
        None,
    )

    # 如果已有处罚记录，直接返回
    if case_penalty:
        return {"case_id": case_id, "from_existing": True, "penalty": case_penalty}

    # 否则基于法规匹配计算
    if case_match:
        law = case_match.get("匹配法规", "")
        liability = {"primary": case_match.get("预测责任方", "待确定"), "ratio": "根据置信度"}
        penalty = calculate_penalty(law, liability)
        return {
            "case_id": case_id,
            "from_existing": False,
            "matched_law": law,
            "confidence": case_match.get("匹配置信度", 0),
            "penalty": penalty,
        }

    return {"case_id": case_id, "error": "未找到法规匹配记录"},


@router.get("/stats/summary")
def stats_summary():
    """事故统计报表汇总"""
    stat_rows = store.rows("stats")
    return {
        "stats": [
            {
                "date": r.get("统计日期", ""),
                "indicator": r.get("指标名称", ""),
                "value": r.get("指标值", ""),
                "yoy_change": r.get("同比变化", ""),
            }
            for r in stat_rows
            if r.get("status") == "已确认"
        ]
    }