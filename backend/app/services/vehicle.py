"""车辆信息领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class VehicleService(BaseModuleService):
    MODULE = "vehicle"
    ENTITY = "涉事车辆"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "车牌号", "车辆类型", "所有人", "保险信息", "损坏部位", "司机"]
    REQUIRED_FIELDS = ["案件编号", "车牌号", "车辆类型"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交涉事车辆": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
