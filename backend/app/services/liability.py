"""责任预测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class LiabilityService(BaseModuleService):
    MODULE = "liability"
    ENTITY = "责任分析"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "预测责任方", "责任比例", "置信度", "分析依据", "预测时间", "模型版本"]
    REQUIRED_FIELDS = ["案件编号", "预测责任方", "责任比例"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交责任分析": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
