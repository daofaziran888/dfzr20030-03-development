"""笔录记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RecordService(BaseModuleService):
    MODULE = "record"
    ENTITY = "询问笔录"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "被询问人", "询问时间", "询问地点", "笔录内容", "记录人", "是否签字"]
    REQUIRED_FIELDS = ["案件编号", "被询问人", "询问时间"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交询问笔录": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
