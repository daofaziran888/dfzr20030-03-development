"""调解记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SettleService(BaseModuleService):
    MODULE = "settle"
    ENTITY = "调解记录"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "调解日期", "参与方", "调解结果", "协议内容", "调解人", "结案状态"]
    REQUIRED_FIELDS = ["案件编号", "调解日期", "参与方"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交调解记录": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
