import asyncio

from fastapi import APIRouter, Depends, HTTPException

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)

from backend.workers.schemas import (
    JobRequest,
    JobResponse,
    JobStatusResponse
)

from backend.workers.service import (
    submit_job,
    get_job_status
)

from backend.security.rate_limit import enforce_rate_limit


router = APIRouter(
    prefix="/api/v1/jobs",
    tags=["Background Jobs"]
)


@router.post(
    "",
    response_model=JobResponse,
    status_code=202,
    dependencies=[Depends(enforce_rate_limit)]
)
async def create_job(
    request: JobRequest,
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    try:

        return await asyncio.to_thread(
            submit_job,
            request,
            current_user.id
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Unable to submit background job"
        )


@router.get(
    "/{job_id}",
    response_model=JobStatusResponse
)
async def retrieve_job_status(
    job_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    try:

        result = await asyncio.to_thread(
            get_job_status,
            job_id,
            current_user.id
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve job status"
        )

    if result is None:

        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return result