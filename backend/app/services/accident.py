"""事故登记领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class AccidentService(BaseModuleService):
    MODULE = "accident"
    ENTITY = "事故案件"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "发生时间", "发生地点", "路面状况", "事故类型", "报案人", "登记员"]
    REQUIRED_FIELDS = ["案件编号", "发生时间", "发生地点"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交事故案件": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
