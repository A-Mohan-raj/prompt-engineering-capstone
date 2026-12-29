import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from pe_capstone.github_client import fetch_pr_diff
from pe_capstone.llm_client import compare_reviews
from pe_capstone.schemas import CompareResponse

app = FastAPI(title="GitHub PR & Code-Review Assistant")


class CompareRequest(BaseModel):
    pr_url: str | None = None
    diff_text: str | None = None


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/compare", response_model=CompareResponse)
def compare_pr_reviews(request: CompareRequest) -> CompareResponse:
    if request.diff_text and request.diff_text.strip():
        diff = request.diff_text.strip()
    elif request.pr_url and request.pr_url.strip():
        try:
            diff = fetch_pr_diff(request.pr_url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Failed to fetch PR diff from GitHub: {exc}",
            ) from exc
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'pr_url' or 'diff_text'.",
        )

    if not diff:
        raise HTTPException(status_code=400, detail="The provided diff is empty.")

    try:
        return compare_reviews(diff)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM review failed: {exc}") from exc