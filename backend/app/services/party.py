"""当事人信息领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PartyService(BaseModuleService):
    MODULE = "party"
    ENTITY = "当事人"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "姓名", "证件号", "伤情", "是否饮酒", "是否逃逸", "角色"]
    REQUIRED_FIELDS = ["案件编号", "姓名", "证件号"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交当事人": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
