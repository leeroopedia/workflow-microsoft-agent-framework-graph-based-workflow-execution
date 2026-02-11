"""Conditional routing workflow: spam detection with branching paths.

This workflow classifies an input email as spam or not-spam using an LLM agent
with a Pydantic ``response_format``, then routes to the appropriate handler
via boolean edge conditions.

Graph:
    SpamDetector --(is_spam=False)--> TransformRequest --> EmailAssistant --> SendEmail
    SpamDetector --(is_spam=True)---> HandleSpam

Input: an AgentExecutorRequest containing the email text
Output: either a drafted reply or a spam notice
"""

import logging
from typing import Any

from agent_framework import (
    Agent,
    AgentExecutor,
    AgentExecutorRequest,
    AgentExecutorResponse,
    Message,
    Workflow,
    WorkflowBuilder,
    WorkflowContext,
    executor,
)
from pydantic import BaseModel
from typing_extensions import Never

from src.utils.client_factory import create_chat_client

logger = logging.getLogger(__name__)


# -- Structured output models ------------------------------------------------

class DetectionResult(BaseModel):
    """Structured output from the spam detection agent."""

    is_spam: bool
    reason: str
    email_content: str


class EmailResponse(BaseModel):
    """Structured output from the email assistant agent."""

    response: str


# -- Edge condition factory ---------------------------------------------------

def get_spam_condition(expected: bool):
    """Return an edge condition that checks ``DetectionResult.is_spam``.

    Args:
        expected: The ``is_spam`` value that activates this edge.

    Returns:
        A callable ``(message) -> bool`` suitable for ``add_edge(condition=...)``.
    """

    def condition(message: Any) -> bool:
        if not isinstance(message, AgentExecutorResponse):
            return True
        try:
            detection = DetectionResult.model_validate_json(message.agent_response.text)
            return detection.is_spam == expected
        except Exception:
            return False

    return condition


# -- Bridge and terminal executors -------------------------------------------

@executor(id="to_email_request")
async def to_email_request(
    response: AgentExecutorResponse, ctx: WorkflowContext[AgentExecutorRequest]
) -> None:
    """Transform a detection result into an AgentExecutorRequest for the email assistant."""
    detection = DetectionResult.model_validate_json(response.agent_response.text)
    user_msg = Message("user", text=detection.email_content)
    await ctx.send_message(AgentExecutorRequest(messages=[user_msg], should_respond=True))


@executor(id="send_email")
async def handle_email_response(
    response: AgentExecutorResponse, ctx: WorkflowContext[Never, str]
) -> None:
    """Parse the assistant reply and yield it as workflow output."""
    email_response = EmailResponse.model_validate_json(response.agent_response.text)
    await ctx.yield_output(f"Email sent:\n{email_response.response}")


@executor(id="handle_spam")
async def handle_spam(
    response: AgentExecutorResponse, ctx: WorkflowContext[Never, str]
) -> None:
    """Yield a spam notice as workflow output."""
    detection = DetectionResult.model_validate_json(response.agent_response.text)
    await ctx.yield_output(f"Email marked as spam: {detection.reason}")


# -- Workflow factory ---------------------------------------------------------

def build_conditional_workflow() -> Workflow:
    """Build the spam-detection conditional routing workflow.

    Returns:
        A Workflow with two conditional branches from the spam detector.
    """
    client = create_chat_client()

    spam_detector = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are a spam detection assistant. Classify the email as spam or not. "
                "Return JSON with fields: is_spam (bool), reason (string), email_content (string). "
                "Always include the original email text in email_content."
            ),
            name="spam_detector",
            default_options={"response_format": DetectionResult},
        )
    )

    email_assistant = AgentExecutor(
        client.as_agent(
            instructions=(
                "You are an email assistant that drafts professional replies. "
                "Return JSON with a single field 'response' containing the drafted reply."
            ),
            name="email_assistant",
            default_options={"response_format": EmailResponse},
        )
    )

    workflow = (
        WorkflowBuilder(start_executor=spam_detector)
        .add_edge(spam_detector, to_email_request, condition=get_spam_condition(False))
        .add_edge(to_email_request, email_assistant)
        .add_edge(email_assistant, handle_email_response)
        .add_edge(spam_detector, handle_spam, condition=get_spam_condition(True))
        .build()
    )
    return workflow
