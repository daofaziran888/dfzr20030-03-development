"""相似案例领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SimilarService(BaseModuleService):
    MODULE = "similar"
    ENTITY = "相似检索"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "相似案例编号", "相似度", "相似维度", "检索时间", "参考价值", "备注"]
    REQUIRED_FIELDS = ["案件编号", "相似案例编号", "相似度"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交相似检索": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
