"""法规库领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class LawlibService(BaseModuleService):
    MODULE = "lawlib"
    ENTITY = "法规条目"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["法规名称", "条款编号", "条款内容", "适用范围", "生效日期", "是否现行", "备注"]
    REQUIRED_FIELDS = ["法规名称", "条款编号", "条款内容"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交法规条目": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
