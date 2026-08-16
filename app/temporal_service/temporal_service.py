import os
from dotenv import load_dotenv
from temporalio.client import Client
import uuid
from typing import List

load_dotenv()


TEMPORAL_HOST      = os.environ["TEMPORAL_HOST"]
TEMPORAL_NAMESPACE = os.environ["TEMPORAL_NAMESPACE"]
TEMPORAL_PDF_PROCESS_TASK_QUEUE = os.environ["TEMPORAL_PDF_PROCESS_TASK_QUEUE"]
TEMPORAL_TASK_QUEUE = os.environ["TEMPORAL_TASK_QUEUE"]


class TemporalService:

    def __init__(self):
        self.client = None

    async def connect(self):
        self.client = await Client.connect(
            TEMPORAL_HOST,
            namespace=TEMPORAL_NAMESPACE,
        )

    async def start_contract_review(self, s3_paths: List[str]):
        #connect to temporal client
        if self.client is None:
            await self.connect()
        
        #workflow_id 
        workflow_id = f"contract-review-{uuid.uuid4()}"

        #start workflow
        await self.client.start_workflow(
        "ContractReviewWorkflow",
        args=[{
            "s3_paths": s3_paths,
            "max_revisions": 3
        }],
        id=workflow_id,
        task_queue=TEMPORAL_TASK_QUEUE,
    )

        return {"workflow_id": workflow_id}
        

    async def get_contract_review_result(self, workflow_id: str):
        #connect to temporal client
        if self.client is None:
            await self.connect()

        #get workflow result
        handle = self.client.get_workflow_handle(workflow_id)
        result = await handle.result()
        return result