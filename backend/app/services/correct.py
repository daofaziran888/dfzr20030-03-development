"""纠错反馈领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class CorrectService(BaseModuleService):
    MODULE = "correct"
    ENTITY = "反馈记录"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "原预测", "人工修正", "修正原因", "反馈人", "反馈日期", "训练价值"]
    REQUIRED_FIELDS = ["案件编号", "原预测", "人工修正"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交反馈记录": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
