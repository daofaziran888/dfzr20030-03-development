"""处罚计算领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PenaltyService(BaseModuleService):
    MODULE = "penalty"
    ENTITY = "处罚建议"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "违法条款", "建议处罚", "计算依据", "在裁量范围", "生成时间", "审核状态"]
    REQUIRED_FIELDS = ["案件编号", "违法条款", "建议处罚"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交处罚建议": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
