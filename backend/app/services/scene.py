"""现场图领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SceneService(BaseModuleService):
    MODULE = "scene"
    ENTITY = "现场图"
    OPERATION_TERM = "提交确认"
    ACTION_HOLD = None
    LIST_FIELDS = ["案件编号", "绘图日期", "绘图人", "图文件", "标注信息", "是否审核", "备注"]
    REQUIRED_FIELDS = ["案件编号", "绘图日期", "绘图人"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"提交确认": "待确认", "提交现场图": "已确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = ["撤回记录"]
