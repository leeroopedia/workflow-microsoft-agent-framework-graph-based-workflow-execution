"""Turn manager executor for human-in-the-loop workflows.

The TurnManagerExecutor coordinates alternating turns between an AI agent and
a human operator. It uses ``ctx.request_info()`` to pause execution and surface
a request to the application layer, and ``@response_handler`` to process the
human's reply and decide whether to continue or complete.
"""

import logging
from dataclasses import dataclass

from agent_framework import (
    AgentExecutorRequest,
    AgentExecutorResponse,
    Executor,
    Message,
    WorkflowContext,
    handler,
    response_handler,
)

logger = logging.getLogger(__name__)


@dataclass
class HumanFeedbackRequest:
    """Payload sent to the application when human input is needed.

    Attributes:
        prompt: A human-readable message describing what feedback is expected.
    """

    prompt: str


class TurnManagerExecutor(Executor):
    """Coordinates turns between an agent and a human in a loop.

    Flow:
    1. ``start()`` kicks off the first agent turn.
    2. ``on_agent_response()`` parses the agent reply and calls
       ``ctx.request_info()`` to pause for human feedback.
    3. ``on_human_feedback()`` processes the human reply, either
       completing the workflow or prompting the agent again.

    Args:
        id: Unique identifier for this executor node.
        done_keyword: The keyword the human types to end the loop (default: ``"done"``).
    """

    def __init__(self, id: str = "turn_manager", done_keyword: str = "done") -> None:
        super().__init__(id=id)
        self._done_keyword = done_keyword

    @handler
    async def start(self, prompt: str, ctx: WorkflowContext[AgentExecutorRequest]) -> None:
        """Begin the interaction loop by sending the initial prompt to the agent.

        Args:
            prompt: The starting message for the agent.
            ctx: Workflow context for sending messages.
        """
        user_msg = Message("user", text=prompt)
        await ctx.send_message(
            AgentExecutorRequest(messages=[user_msg], should_respond=True)
        )

    @handler
    async def on_agent_response(
        self,
        result: AgentExecutorResponse,
        ctx: WorkflowContext,
    ) -> None:
        """Handle the agent's response and pause for human feedback.

        Args:
            result: The agent's response including text output.
            ctx: Workflow context for requesting human info.
        """
        agent_text = result.agent_response.text
        logger.info("Agent responded: %s", agent_text[:100])

        prompt = (
            f"Agent says: {agent_text}\n"
            f"Type your feedback, or '{self._done_keyword}' to finish:"
        )
        await ctx.request_info(
            request_data=HumanFeedbackRequest(prompt=prompt),
            response_type=str,
        )

    @response_handler
    async def on_human_feedback(
        self,
        original_request: HumanFeedbackRequest,
        feedback: str,
        ctx: WorkflowContext[AgentExecutorRequest, str],
    ) -> None:
        """Process the human's feedback and continue or finish the loop.

        Args:
            original_request: The original request payload that was sent.
            feedback: The human's text reply.
            ctx: Workflow context for sending messages or yielding output.
        """
        reply = feedback.strip().lower()

        if reply == self._done_keyword:
            logger.info("Human indicated completion.")
            await ctx.yield_output("Workflow completed by human.")
            return

        logger.info("Human feedback: %s", reply)
        user_msg = Message("user", text=f"User feedback: {feedback}")
        await ctx.send_message(
            AgentExecutorRequest(messages=[user_msg], should_respond=True)
        )
