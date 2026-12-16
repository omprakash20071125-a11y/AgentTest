from agenttest.core.agent import Agent


def sample_agent(message):
    return "Hello!"


def test_agent_registration():

    agent = Agent.from_callable(
        sample_agent,
        name="Test Agent"
    )

    assert agent.name == "Test Agent"
    assert agent.runner is sample_agent


def test_agent_default_name():

    agent = Agent.from_callable(sample_agent)

    assert agent.name == "sample_agent"