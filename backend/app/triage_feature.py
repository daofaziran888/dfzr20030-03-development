"""TF-IDF 法规匹配分类器：事故描述匹配法规条款 + 低置信度转人工研判 + 反馈重训练。"""

from collections import Counter
from contextlib import closing
from math import log, sqrt
import os
from pathlib import Path
import re
import sqlite3

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/triage", tags=["法规匹配"])

# 法规条款分类样本库：基于《道路交通安全法》常见条款
SAMPLES = {
    "第38条-信号通行": [
        "红绿灯路口车辆闯红灯造成侧面碰撞事故",
        "驾驶员未按交通信号灯指示通行引发追尾",
        "在设有交通信号灯的路口忽视红灯直接通行",
        "路口转弯车辆未避让直行车辆发生碰撞",
        "驾驶员通过黄灯闪烁路口未减速撞到行人",
        "有信号灯控制的交叉路口违反指示标志通行",
    ],
    "第43条-安全距离": [
        "高速公路上车辆跟车过近前车急刹导致追尾",
        "城市道路车辆未保持安全车距追尾前车",
        "雨天湿滑路面车辆未加大跟车距离造成事故",
        "行驶中前车突然减速后方车辆未及时刹车碰撞",
        "隧道内车辆未保持安全车距连环追尾",
        "货车超载导致制动距离延长追尾前车",
    ],
    "第45条-超车规定": [
        "弯道路段强行超车与对向来车发生正面碰撞",
        "坡道顶部视线不良处违法超车造成事故",
        "驾驶员在隧道内压实线超车引发刮擦",
        "雨天路面湿滑强行超车导致车辆失控碰撞",
        "交叉路口附近违法超车与转弯车辆碰撞",
        "在没有超车条件的狭窄路段强行超车刮擦",
    ],
    "第35条-右侧通行": [
        "驾驶员逆向行驶与正常通行车辆迎面相撞",
        "单行道上车辆违法逆向行驶造成堵塞和擦碰",
        "高速公路出口匝道逆行引发严重交通事故",
        "摩托车占用对向车道超车与来车碰撞",
        "夜间逆向行驶未开启灯光与对向来车相撞",
        "借道超车未及时返回原车道影响对向车辆",
    ],
    "第51条-安全带": [
        "乘客未系安全带急刹车时撞上前排座椅受伤",
        "驾驶员未系安全带在碰撞中被抛出车外重伤",
        "后排乘客未使用安全带在翻滚事故中甩出",
        "儿童未使用安全座椅急刹时碰撞前座",
        "货运车辆副驾驶位人员未系安全带甩出",
    ],
    "第22条-饮酒驾车": [
        "驾驶员饮酒后操作反应迟钝追尾前车",
        "酒驾司机在路口未能及时避让行人造成事故",
        "驾驶员醉酒后车辆失控冲入逆行车道碰撞",
        "酒后驾车在高速公路上蛇形行驶引发多车事故",
        "饮酒司机闯红灯与正常通行车辆侧面碰撞",
        "醉驾人员夜间驾车撞上路边护栏翻车",
    ],
}


class AccidentInput(BaseModel):
    text: str = Field(min_length=2, max_length=1500, pattern=r"\S")


class LawReview(BaseModel):
    label: str
    confidence_correction: float | None = None


def connect():
    path = Path(os.environ.get("TRIAGE_DB", "runtime/triage.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE IF NOT EXISTS feedback ("
        "id INTEGER PRIMARY KEY, "
        "text TEXT NOT NULL, "
        "suggested TEXT, "
        "score REAL, "
        "example TEXT, "
        "reviewed TEXT, "
        "confidence_correction REAL)"
    )
    return db


def tokens(text):
    chunks = re.findall(r"[\u3400-\u9fff]+|[a-z0-9]+", text.lower())
    return Counter(
        token
        for chunk in chunks
        for token in (
            [chunk]
            if chunk.isascii() or len(chunk) == 1
            else [chunk[i : i + 2] for i in range(len(chunk) - 1)]
        )
    )


def classify(text, examples):
    documents = [tokens(sample) for _, sample in examples]
    frequency = Counter(term for doc in documents for term in doc)

    def vector(counts):
        return {
            t: (1 + log(n)) * (1 + log((1 + len(documents)) / (1 + frequency[t])))
            for t, n in counts.items()
        }

    query = vector(tokens(text))
    query_norm = sqrt(sum(v * v for v in query.values()))
    scores = {}
    for (label, sample), doc in zip(examples, documents):
        vec = vector(doc)
        denom = query_norm * sqrt(sum(v * v for v in vec.values()))
        sim = sum(v * vec.get(t, 0) for t, v in query.items()) / denom if denom else 0
        if label not in scores or sim > scores[label][0]:
            scores[label] = (sim, sample)
    ranked = sorted(scores, key=lambda label: scores[label][0], reverse=True)
    best = ranked[0]
    score, sample = scores[best]
    runner_up = scores[ranked[1]][0] if len(ranked) > 1 else 0.0
    certain = score >= 0.15 and score - runner_up >= 0.04
    return (best if certain else None, round(score, 4), sample if score else None)


def predict_liability(accident_desc, matched_law, score):
    """根据事故描述和匹配法规预测责任方和比例"""
    # 基于法规类型推断默认责任比例
    liability_map = {
        "第38条-信号通行": {"primary": "闯红灯方", "ratio": 100, "reason": "违反交通信号灯指示通行负全责"},
        "第43条-安全距离": {"primary": "后车", "ratio": 100, "reason": "未保持安全距离追尾前车负全责"},
        "第45条-超车规定": {"primary": "超车方", "ratio": 100, "reason": "违法超车方承担全部责任"},
        "第35条-右侧通行": {"primary": "逆行方", "ratio": 100, "reason": "逆向行驶方承担全部责任"},
        "第51条-安全带": {"primary": "无责任方", "ratio": 0, "reason": "安全带问题属自身防护不影响事故责任划分"},
        "第22条-饮酒驾车": {"primary": "饮酒方", "ratio": 100, "reason": "饮酒驾车方负全部责任"},
    }

    # 特殊情况处理
    if "双方" in accident_desc or "均有过错" in accident_desc:
        return {"primary": "双方", "ratio": "各50%", "reason": "双方均存在违法行为按同等责任处理"}

    if score < 0.15:
        return {"primary": "待人工研判", "ratio": "待定", "reason": "匹配置信度低需交警复核"}

    default = liability_map.get(matched_law, {"primary": "待确定", "ratio": 50, "reason": "需进一步分析"})
    return {"primary": default["primary"], "ratio": f"{default['ratio']}%", "reason": default["reason"]}


def extract_clues(accident_desc):
    """从事故描述中提取关键线索"""
    clues = []
    keywords = {
        "闯红灯": "违反信号灯",
        "追尾": "未保持安全距离",
        "逆向": "违章逆行",
        "饮酒": "涉嫌酒驾",
        "超车": "违法超车",
        "未系安全带": "违反安全规定",
        "超速": "超速行驶",
        "雨天": "天气因素",
        "夜间": "光线因素",
        "湿滑": "路面因素",
        "转弯": "转弯未让行",
        "行人": "涉及行人",
    }
    for kw, clue_type in keywords.items():
        if kw in accident_desc:
            clues.append({"content": f"{clue_type}-事故描述含'{kw}'", "type": clue_type, "key": True})
    return clues


def calculate_penalty(law_clause, liability_result):
    """根据匹配法规自动计算处罚建议"""
    penalty_rules = {
        "第38条-信号通行": {"violation": "违反交通信号灯通行", "fine": "200元", "points": 6, "extra": "造成事故从重处罚"},
        "第43条-安全距离": {"violation": "未保持安全车距", "fine": "200元", "points": 2, "extra": "高速公路上加重处罚"},
        "第45条-超车规定": {"violation": "违法超车", "fine": "200元", "points": 3, "extra": "造成事故吊销驾照"},
        "第35条-右侧通行": {"violation": "逆向行驶", "fine": "200元", "points": 12, "extra": "可并处吊销驾驶证"},
        "第51条-安全带": {"violation": "未按规定使用安全带", "fine": "50元", "points": 2, "extra": ""},
        "第22条-饮酒驾车": {"violation": "饮酒后驾驶机动车", "fine": "1000-2000元", "points": 12, "extra": "暂扣驾照6个月；醉驾追究刑事责任"},
    }
    penalty = penalty_rules.get(law_clause, {"violation": "待确定", "fine": "待计算", "points": 0, "extra": ""})
    return {
        "violation": penalty["violation"],
        "suggested_penalty": f"罚款{penalty['fine']}，记{penalty['points']}分",
        "fine": penalty["fine"],
        "points": penalty["points"],
        "extra": penalty["extra"],
        "liable_party": liability_result.get("primary", "待确定"),
    }


@router.post("/predict")
def predict(item: AccidentInput):
    text = item.text.strip()
    if len(text) < 2:
        raise HTTPException(422, "请至少输入两个字符")
    with closing(connect()) as db, db:
        base = [(k, s) for k, samples in SAMPLES.items() for s in samples]
        corpus = {sample: label for label, sample in base}
        for row in db.execute(
            "SELECT text,reviewed FROM feedback WHERE reviewed IS NOT NULL ORDER BY id"
        ):
            corpus[row["text"]] = row["reviewed"]
        label, score, source = classify(text, [(k, s) for s, k in corpus.items()])
        liability = predict_liability(text, label, score)
        clues = extract_clues(text)
        penalty = calculate_penalty(label, liability)
        cursor = db.execute(
            "INSERT INTO feedback(text,suggested,score,example) VALUES(?,?,?,?)",
            (text, label, score, source),
        )
        return dict(
            id=cursor.lastrowid,
            text=text,
            suggested=label,
            score=score,
            example=source,
            reviewed=None,
            confidence_correction=None,
            liability=liability,
            clues=clues,
            clues_count=len(clues),
            penalty=penalty,
        )


@router.post("/predict/batch")
def predict_batch(texts: list[str]):
    """批量法规匹配分析"""
    results = []
    for text in texts:
        results.append(predict(AccidentInput(text=text)))
    return {"total": len(results), "results": results}


@router.get("/recent")
def recent():
    with closing(connect()) as db:
        items = [
            dict(r)
            for r in db.execute("SELECT * FROM feedback ORDER BY id DESC LIMIT 50")
        ]
        stats = {}
        for law in SAMPLES:
            stats[law] = 0
        stats["未确定"] = 0
        for item in items:
            label = item.get("reviewed") or item.get("suggested") or "未确定"
            if label in stats:
                stats[label] += 1
            else:
                stats["未确定"] += 1
        return {
            "labels": list(SAMPLES),
            "items": items,
            "stats": stats,
            "model_version": "law-match-v1.0",
        }


@router.post("/{item_id}/review")
def review(item_id: int, item: LawReview):
    if item.label not in SAMPLES:
        raise HTTPException(422, "未知法规条款")
    with closing(connect()) as db, db:
        row = db.execute("SELECT * FROM feedback WHERE id=?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(404, "反馈不存在")
        db.execute(
            "UPDATE feedback SET reviewed=?, confidence_correction=? WHERE id=?",
            (item.label, item.confidence_correction, item_id),
        )
        return dict(
            id=item_id,
            reviewed=item.label,
            original_suggested=row["suggested"],
            original_score=row["score"],
            corrected=(row["suggested"] != item.label),
        )


@router.get("/stats")
def triage_stats():
    """获取法规匹配统计概览"""
    with closing(connect()) as db:
        total = db.execute("SELECT COUNT(*) as cnt FROM feedback").fetchone()["cnt"]
        reviewed = db.execute(
            "SELECT COUNT(*) as cnt FROM feedback WHERE reviewed IS NOT NULL"
        ).fetchone()["cnt"]
        low_confidence = db.execute(
            "SELECT COUNT(*) as cnt FROM feedback WHERE score < 0.15 AND suggested IS NOT NULL"
        ).fetchone()["cnt"]
        return {
            "total_predictions": total,
            "reviewed_count": reviewed,
            "low_confidence_count": low_confidence,
            "review_rate": round(reviewed / total * 100, 1) if total else 0,
            "law_clauses": list(SAMPLES.keys()),
        }


@router.get("/similar-cases")
def similar_cases(text: str, top_k: int = 5):
    """TF-IDF相似案例检索：按向量相似度排序历史案例"""
    with closing(connect()) as db:
        # 用已标注的反馈作为案例库
        reviewed = db.execute(
            "SELECT text, reviewed FROM feedback WHERE reviewed IS NOT NULL"
        ).fetchall()
        if not reviewed:
            return {"cases": [], "message": "暂无参考案例"}

        query_vec = {}
        query_tokens = tokens(text)
        all_docs = [tokens(r["text"]) for r in reviewed]
        frequency = Counter(term for doc in all_docs for term in doc)

        def vector(counts):
            return {
                t: (1 + log(n)) * (1 + log((1 + len(all_docs)) / (1 + frequency[t])))
                for t, n in counts.items()
            }

        query_vec = vector(query_tokens)
        query_norm = sqrt(sum(v * v for v in query_vec.values()))

        results = []
        for row in reviewed:
            doc_vec = vector(tokens(row["text"]))
            denom = query_norm * sqrt(sum(v * v for v in doc_vec.values()))
            if denom:
                sim = sum(v * doc_vec.get(t, 0) for t, v in query_vec.items()) / denom
                results.append({
                    "case_text": row["text"],
                    "law_clause": row["reviewed"],
                    "similarity": round(sim, 4),
                })

        results.sort(key=lambda x: x["similarity"], reverse=True)
        return {"cases": results[:top_k], "total_similar": len(results)}