from pydantic import BaseModel
from typing import List

class StartReviewRequest(BaseModel):
    s3_paths: List[str]
    max_revisions: int = 2
