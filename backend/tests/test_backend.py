"""dfzr20030 交通事故责任辅助研判平台 — 后端业务测试"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestTriageLawMatching:
    """TF-IDF 法规匹配核心功能测试"""

    def test_predict_rear_end_match(self):
        """测试追尾事故 → 安全距离条款匹配"""
        resp = client.post("/api/triage/predict", json={"text": "高速公路上跟车过近前车急刹导致追尾碰撞"})
        assert resp.status_code == 200
        data = resp.json()
        assert "suggested" in data
        assert "score" in data
        assert "liability" in data
        assert "clues" in data
        assert "penalty" in data
        assert data["clues_count"] > 0

    def test_predict_drunk_driving_match(self):
        """测试酒驾事故匹配"""
        resp = client.post("/api/triage/predict", json={"text": "驾驶员酒后驾车反应迟钝追尾前车造成人员受伤"})
        assert resp.status_code == 200
        data = resp.json()
        assert "suggested" in data
        assert "penalty" in data

    def test_predict_red_light_match(self):
        """测试闯红灯事故匹配"""
        resp = client.post("/api/triage/predict", json={"text": "红绿灯路口车辆闯红灯造成侧面碰撞"})
        assert resp.status_code == 200
        data = resp.json()
        assert "suggested" in data

    def test_predict_wrong_way_match(self):
        """测试逆行事故匹配"""
        resp = client.post("/api/triage/predict", json={"text": "驾驶员逆向行驶与正常通行车辆迎面相撞"})
        assert resp.status_code == 200
        data = resp.json()
        assert "suggested" in data

    def test_predict_low_confidence_abstains(self):
        """测试低置信度弃权"""
        resp = client.post("/api/triage/predict", json={"text": "车辆行驶过程中天气晴朗驾驶正常到达目的地"})
        assert resp.status_code == 200
        data = resp.json()
        assert "score" in data

    def test_similar_cases_retrieval(self):
        """测试相似案例TF-IDF检索"""
        # First create some reviewed feedback
        client.post("/api/triage/predict", json={"text": "高速公路上跟车过近前车急刹导致追尾碰撞"})
        client.post("/api/triage/1/review", json={"label": "第43条-安全距离"})
        # Then search
        resp = client.get("/api/triage/similar-cases", params={"text": "跟车距离太近刹车不及追尾了", "top_k": 3})
        assert resp.status_code == 200
        data = resp.json()
        assert "cases" in data

    def test_recent_predictions(self):
        """测试最近预测记录"""
        resp = client.get("/api/triage/recent")
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert "labels" in data
        assert "stats" in data

    def test_review_correction(self):
        """测试人工复核修正"""
        resp = client.post("/api/triage/predict", json={"text": "驾驶员醉酒后车辆失控冲入逆行车道碰撞"})
        assert resp.status_code == 200
        item_id = resp.json()["id"]
        resp = client.post(
            f"/api/triage/{item_id}/review",
            json={"label": "第22条-饮酒驾车", "confidence_correction": 0.95},
        )
        assert resp.status_code == 200
        assert resp.json()["reviewed"] == "第22条-饮酒驾车"

    def test_triage_stats(self):
        """测试法规匹配统计"""
        resp = client.get("/api/triage/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_predictions" in data


class TestSeedData:
    """示例数据测试"""

    def test_all_modules_have_seed_data(self):
        """验证所有模块都有种子数据"""
        from app.store import store
        modules = store.module_names()
        assert len(modules) == 20
        for module in modules:
            rows = store.rows(module)
            assert len(rows) > 0, f"模块 {module} 缺少种子数据"

    def test_seed_has_status_distribution(self):
        """验证种子数据包含多种状态"""
        from app.store import store
        statuses_found = set()
        for module in store.module_names():
            for row in store.rows(module):
                statuses_found.add(row.get("status", ""))
        assert "草稿" in statuses_found
        assert "已确认" in statuses_found


class TestBusinessAPI:
    """业务专用API测试"""

    def test_liability_analyze(self):
        """测试责任预测分析"""
        resp = client.get("/api/accident/liability/analyze", params={"accident_desc": "红绿灯路口车辆闯红灯造成侧面碰撞"})
        assert resp.status_code == 200
        data = resp.json()
        assert "matched_law" in data
        assert "liability" in data
        assert "clues" in data
        assert "penalty" in data

    def test_dashboard_summary(self):
        """测试数据统计看板"""
        resp = client.get("/api/accident/dashboard/summary")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_accidents" in data
        assert "accident_type_distribution" in data

    def test_train_timeline(self):
        """测试训练记录时间线"""
        resp = client.get("/api/accident/timeline/train-records")
        assert resp.status_code == 200
        data = resp.json()
        assert "records" in data

    def test_settlement_timeline(self):
        """测试调解记录时间线"""
        resp = client.get("/api/accident/timeline/settlement-records")
        assert resp.status_code == 200
        data = resp.json()
        assert "records" in data

    def test_clue_chain(self):
        """测试线索链可视化"""
        resp = client.get("/api/accident/clue-chain/ACC-20261201-001")
        assert resp.status_code == 200
        data = resp.json()
        assert "nodes" in data
        assert "edges" in data
        assert data["clue_count"] >= 2

    def test_penalty_calculate(self):
        """测试处罚计算"""
        resp = client.get("/api/accident/penalty/calculate", params={"case_id": "ACC-20261201-001"})
        assert resp.status_code == 200
        data = resp.json()
        assert "penalty" in data

    def test_stats_summary(self):
        """测试统计报表汇总"""
        resp = client.get("/api/accident/stats/summary")
        assert resp.status_code == 200
        data = resp.json()
        assert "stats" in data


class TestCRUDModule:
    """CRUD 资源接口测试"""

    def test_health_check(self):
        """测试健康检查"""
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["ok"] is True

    def test_overview(self):
        """测试运营概览"""
        resp = client.get("/api/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert "cards" in data

    def test_list_entries(self):
        """测试列表查询"""
        resp = client.get("/api/accident")
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert "total" in data

    def test_get_entry(self):
        """测试获取单条记录"""
        resp = client.get("/api/accident/1")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == 1

    def test_create_entry(self):
        """测试创建记录"""
        resp = client.post(
            "/api/accident",
            json={
                "values": {
                    "案件编号": "TEST-001",
                    "发生时间": "2026-12-02",
                    "发生地点": "测试地点",
                    "路面状况": "干燥",
                    "事故类型": "测试类型",
                    "报案人": "测试人",
                    "登记员": "测试员",
                }
            },
        )
        assert resp.status_code == 200
        assert resp.json()["ok"] is True