
from pydantic import BaseModel, ConfigDict


class AgentTestConfig(BaseModel):
    """Global configuration for AgentTest."""

    model_config = ConfigDict(frozen=True)

    capture_input: bool = True
    capture_output: bool = True
