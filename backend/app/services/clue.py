"""线索链领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ClueService(BaseModuleService):
    MODULE = "clue"
    ENTITY = "线索记录"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "线索编号", "线索内容", "来源证据", "关联度", "提取时间", "是否关键"]
    REQUIRED_FIELDS = ["案件编号", "线索编号", "线索内容"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交线索记录": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
