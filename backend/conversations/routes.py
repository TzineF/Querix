from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.session import get_db

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)

from backend.conversations.schemas import (
    ConversationCreate,
    ConversationResponse,
    MessageResponse
)

from backend.conversations.service import (
    create_conversation,
    get_conversation,
    list_conversations,
    get_messages
)


router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"]
)


# Create a conversation
@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_conversation_endpoint(
    request: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    conversation = await create_conversation(
        db,
        request.title,
        current_user.id
    )

    return conversation


# List conversations belonging to the authenticated user
@router.get(
    "",
    response_model=list[ConversationResponse]
)
async def list_conversations_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    conversations = await list_conversations(
        db,
        current_user.id
    )

    return conversations


# Retrieve messages from a conversation
@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
async def get_conversation_messages(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    conversation = await get_conversation(
        db,
        conversation_id,
        current_user.id
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    messages = await get_messages(
        db,
        conversation_id
    )

    return messages