"""人工研判领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ReviewService(BaseModuleService):
    MODULE = "review"
    ENTITY = "研判记录"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "研判人", "研判意见", "是否采纳", "研判日期", "修改责任方", "处理结果"]
    REQUIRED_FIELDS = ["案件编号", "研判人", "研判意见"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交研判记录": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
