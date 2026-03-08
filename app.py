import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from repo_processor import prepare_repository_context
from llm_service import generate_summary

app = FastAPI(title="Repo Summarizer")

logger = logging.getLogger(__name__)


class SummarizeRequest(BaseModel):
    github_url: str


@app.post("/summarize")
def summarize(request: SummarizeRequest):

    try:
        repo_context = prepare_repository_context(request.github_url)

        if not repo_context:
            raise HTTPException(
                status_code=400,
                detail="Unable to process repository"
            )
        
        result = generate_summary(repo_context)

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.exception("Unexpected error during summarization")

        return {
            "status": "error",
            "message": str(e)
        }