"""领域服务注册表：通用资源路由按模块 key 分派到独立业务服务。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.accident import AccidentService
from app.services.vehicle import VehicleService
from app.services.party import PartyService
from app.services.evidence import EvidenceService
from app.services.lawlib import LawlibService
from app.services.caselib import CaselibService
from app.services.match import MatchService
from app.services.liability import LiabilityService
from app.services.similar import SimilarService
from app.services.review import ReviewService
from app.services.assign import AssignService
from app.services.correct import CorrectService
from app.services.train import TrainService
from app.services.schema import SchemaService
from app.services.clue import ClueService
from app.services.penalty import PenaltyService
from app.services.record import RecordService
from app.services.scene import SceneService
from app.services.settle import SettleService
from app.services.stats import StatsService

SERVICES: dict[str, BaseModuleService] = {
    "accident": AccidentService(),
    "vehicle": VehicleService(),
    "party": PartyService(),
    "evidence": EvidenceService(),
    "lawlib": LawlibService(),
    "caselib": CaselibService(),
    "match": MatchService(),
    "liability": LiabilityService(),
    "similar": SimilarService(),
    "review": ReviewService(),
    "assign": AssignService(),
    "correct": CorrectService(),
    "train": TrainService(),
    "schema": SchemaService(),
    "clue": ClueService(),
    "penalty": PenaltyService(),
    "record": RecordService(),
    "scene": SceneService(),
    "settle": SettleService(),
    "stats": StatsService(),
}


def service_for(module: str) -> BaseModuleService | None:
    return SERVICES.get(module)
