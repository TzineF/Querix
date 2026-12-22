
import asyncio
import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.schemas import QueryRequest, QueryResponse
from backend.api.dependencies import get_agent_service
from backend.database.session import get_db
from backend.security.rate_limit import enforce_rate_limit

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)

from backend.conversations.service import (
    get_conversation,
    get_messages,
    save_query_turn
)

from backend.connections.service import get_database_target
from backend.connections.target import DatabaseTarget, use_target

from backend.schema.service import (
    DatabaseUnavailableError,
    load_schema
)
from backend.schema.prompt import render_schema
from backend.workspace.service import record_audit


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["SQLAgent"]
)


@router.get("/health")
async def health_check():

    return {"status": "healthy"}


@router.get("/schema")
async def get_database_schema(
    target: DatabaseTarget | None = Depends(get_database_target)
):

    try:

        with use_target(target):
            tables = await asyncio.to_thread(load_schema)

        return {
            "schema": render_schema(tables),
            "tables": [
                table.model_dump(mode="json")
                for table in tables
            ]
        }

    except DatabaseUnavailableError as exc:

        logger.warning("Connected database unavailable", exc_info=True)

        raise HTTPException(status_code=502, detail=str(exc))

    except Exception:

        logger.exception("Schema retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve database schema"
        )


@router.post(
    "/query",
    response_model=QueryResponse,
    dependencies=[Depends(enforce_rate_limit)]
)
async def query_database(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db),
    agent_service=Depends(get_agent_service),
    current_user: AuthenticatedUser = Depends(get_current_user),
    target: DatabaseTarget | None = Depends(get_database_target)
):

    try:

        conversation_history = ""

        if request.conversation_id is not None:

            conversation = await get_conversation(
                db,
                request.conversation_id,
                current_user.id
            )

            if conversation is None:

                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )

            messages = await get_messages(
                db,
                request.conversation_id
            )

            conversation_history = json.dumps(
                [
                    {
                        "role": message.role,
                        "content": message.content
                    }
                    for message in messages[-10:]
                ],
                ensure_ascii=False
            )

            await db.rollback()

        agent_args = {
            "question": request.question,
            "max_retries": request.max_retries
        }

        if conversation_history:

            agent_args["conversation_history"] = (
                conversation_history
            )

        with use_target(target):
            result = await agent_service(**agent_args)

        generation = result.get("generation")

        response = QueryResponse(
            question=request.question,
            status=result.get("status", "failed"),
            sql=result.get("sql"),
            explanation=generation.explanation if generation else None,
            provider=generation.provider if generation else None,
            model=generation.model if generation else None,
            retry_count=result.get("retry_count", 0),
            execution=result.get("execution"),
            error=result.get("error"),
            conversation_id=request.conversation_id
        )

        record_audit(
            db,
            current_user.id,
            "query.executed",
            {
                "status": response.status,
                "provider": response.provider,
                "model": response.model,
                "retry_count": response.retry_count,
                "conversation_id": (
                    str(request.conversation_id)
                    if request.conversation_id
                    else None
                )
            }
        )

        if request.conversation_id is not None:

            response_data = response.model_dump(
                mode="json"
            )

            assistant_answer = json.dumps(
                {
                    "explanation": response.explanation,
                    "sql": response.sql,
                    "execution": response_data.get("execution"),
                    "error": response.error
                },
                ensure_ascii=False
            )

            await save_query_turn(
                db=db,
                conversation_id=request.conversation_id,
                question=request.question,
                answer=assistant_answer,
                sql=response.sql,
                status=response.status,
                result=response_data.get("execution")
            )

        else:

            await db.commit()

        return response

    except HTTPException:

        raise

    except DatabaseUnavailableError as exc:

        logger.warning("Connected database unavailable", exc_info=True)

        raise HTTPException(status_code=502, detail=str(exc))

    except Exception:

        await db.rollback()

        logger.exception("SQLAgent query failed")

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the query"
        )
