"""Chat client factory for creating LLM clients from environment configuration.

Supports Azure OpenAI (via AzureCliCredential or API key) and OpenAI.
The provider is selected by the ``LLM_PROVIDER`` environment variable,
defaulting to ``"azure_openai"``.

Environment variables:
    LLM_PROVIDER: ``"azure_openai"`` (default) or ``"openai"``
    OPENAI_API_KEY: Required when using the OpenAI provider
    AZURE_OPENAI_ENDPOINT: Azure endpoint (used by AzureOpenAIChatClient)
    AZURE_OPENAI_CHAT_DEPLOYMENT_NAME: Azure deployment name
"""

import logging
import os

logger = logging.getLogger(__name__)


def create_chat_client():
    """Create and return an LLM chat client based on environment configuration.

    Returns:
        A chat client instance (AzureOpenAIChatClient or OpenAIChatClient).

    Raises:
        ValueError: If the configured provider is not recognized.
        ImportError: If required provider packages are not installed.
    """
    provider = os.environ.get("LLM_PROVIDER", "azure_openai").lower()

    if provider == "azure_openai":
        from agent_framework.azure import AzureOpenAIChatClient
        from azure.identity import AzureCliCredential

        logger.info("Creating AzureOpenAIChatClient with AzureCliCredential")
        return AzureOpenAIChatClient(credential=AzureCliCredential())

    elif provider == "openai":
        from agent_framework.openai import OpenAIChatClient

        logger.info("Creating OpenAIChatClient")
        return OpenAIChatClient()

    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER: '{provider}'. "
            "Supported values: 'azure_openai', 'openai'"
        )
