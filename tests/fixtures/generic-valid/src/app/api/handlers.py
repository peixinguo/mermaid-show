from app.core.service import normalize
from app.shared.types import TaskRecord


def handle(record: TaskRecord) -> TaskRecord:
    return normalize(record)
