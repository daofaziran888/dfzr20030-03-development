"""案例库领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class CaselibService(BaseModuleService):
    MODULE = "caselib"
    ENTITY = "参考案例"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案例编号", "案例名称", "事故类型", "责任认定", "处罚结果", "入库日期", "关键词"]
    REQUIRED_FIELDS = ["案例编号", "案例名称", "事故类型"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交参考案例": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
