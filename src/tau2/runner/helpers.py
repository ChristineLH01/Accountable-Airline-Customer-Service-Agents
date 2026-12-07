"""
Helper functions for task loading, run configuration, and metadata.
"""

import hashlib
import json
from typing import Optional

from tau2.data_model.simulation import (
    AgentInfo,
    Info,
    PromptInfo,
    RunConfig,
    UserInfo,
)
from tau2.data_model.tasks import Task
from tau2.environment.environment import EnvironmentInfo
from tau2.registry import RegistryInfo, registry
from tau2.utils.utils import get_commit_hash, get_now


def get_options() -> RegistryInfo:
    """Returns available options (domains, agents, users, task sets) from the registry."""
    return registry.get_info()


def get_environment_info(
    domain_name: str,
    include_tool_info: bool = False,
    env_kwargs: Optional[dict] = None,
) -> EnvironmentInfo:
    """Get information about the environment for a registered domain."""
    env_constructor = registry.get_env_constructor(domain_name)
    if env_kwargs is None:
        env_kwargs = {}
    return env_constructor(**env_kwargs).get_info(include_tool_info=include_tool_info)


def load_task_splits(task_set_name: str) -> Optional[dict[str, list[str]]]:
    """Load the task splits for a given task set."""
    task_split_loader = registry.get_task_splits_loader(task_set_name)
    if task_split_loader is None:
        return None
    return task_split_loader()


def load_tasks(
    task_set_name: str,
    task_split_name: Optional[str] = None,
    task_kwargs: Optional[dict] = None,
) -> list[Task]:
    """Load tasks for a given task set, optionally filtering by split."""
    task_loader = registry.get_tasks_loader(task_set_name)
    tasks = task_loader(task_split_name=task_split_name, **(task_kwargs or {}))
    return tasks


def get_tasks(
    task_set_name: str,
    task_split_name: Optional[str] = None,
    task_ids: Optional[list[str]] = None,
    num_tasks: Optional[int] = None,
    task_kwargs: Optional[dict] = None,
) -> list[Task]:
    """Load registered tasks with optional filtering by IDs and count.

    Raises:
        ValueError: If task_ids are specified but some are not found.
    """
    tasks = load_tasks(
        task_set_name=task_set_name,
        task_split_name=task_split_name,
        task_kwargs=task_kwargs,
    )
    return filter_tasks(tasks, task_ids=task_ids, num_tasks=num_tasks)


def filter_tasks(
    tasks: list[Task],
    *,
    task_ids: Optional[list[str]] = None,
    num_tasks: Optional[int] = None,
) -> list[Task]:
    """Apply explicit task IDs (all must exist) and then a count limit."""
    if task_ids is not None:
        selected = [task for task in tasks if task.id in task_ids]
        if len(selected) != len(task_ids):
            missing = set(task_ids) - {task.id for task in selected}
            raise ValueError(f"Not all tasks were found: {sorted(missing)}")
        tasks = selected
    if num_tasks is not None:
        tasks = tasks[:num_tasks]
    return tasks


def select_run_tasks(config: RunConfig) -> list[Task]:
    """A run's tasks: the configured task set and split, filtered by the config."""
    return get_tasks(
        task_set_name=config.task_set_name or config.domain,
        task_split_name=config.task_split_name,
        task_ids=config.task_ids,
        num_tasks=config.num_tasks,
    )


def make_run_name(config: RunConfig) -> str:
    """Generate a run name from the run config."""
    clean_llm_agent_name = [x for x in config.llm_agent.split("/") if x][-1]
    agent_name = f"{config.agent}_{clean_llm_agent_name}"

    clean_llm_user_name = [x for x in config.llm_user.split("/") if x][-1]
    user_name = f"{config.user}_{clean_llm_user_name}"

    return (
        f"{get_now(use_compact_format=True)}_{config.domain}_{agent_name}_{user_name}"
    )


def _sha256(value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def get_prompt_info(domain: str, config: Optional[RunConfig] = None) -> PromptInfo:
    """The agent policy text and the user simulator scaffold a run uses; with a
    config, also digests of the agent's system prompt (for the run's first task)
    and of its tool schemas."""
    from tau2.runner.build import agent_domain_policy, build_agent, build_environment
    from tau2.user.guidelines import GUIDELINE_TEMPLATE_VERSION, simulation_guidelines
    from tau2.user.personas import persona_catalog_path

    environment = build_environment(domain)
    policy = agent_domain_policy(environment)
    agent_prompt = tools = None
    if config is not None:
        schemas = [t.openai_schema for t in environment.get_tools()]
        tools = _sha256(schemas)
        try:
            tasks = select_run_tasks(config)
            agent = build_agent(
                config.agent,
                environment,
                llm=config.llm_agent,
                llm_args=config.llm_args_agent,
                task=tasks[0] if tasks else None,
            )
            prompt = getattr(agent, "system_prompt", None)
            agent_prompt = _sha256(prompt) if prompt else None
            # Tools only the agent sees (e.g. agent B's private record tools).
            private = [t.openai_schema for t in getattr(agent, "private_tools", [])]
            if private:
                tools = _sha256(schemas + private)
        except Exception:  # an agent that cannot be built here records no digest
            agent_prompt = None
    catalog = persona_catalog_path(domain)
    scaffold = json.dumps(
        [
            simulation_guidelines(use_tools=False),
            simulation_guidelines(use_tools=True),
            catalog.read_text(encoding="utf-8") if catalog.exists() else None,
        ]
    )
    return PromptInfo(
        agent_policy=policy,
        agent_policy_sha256=hashlib.sha256(policy.encode()).hexdigest(),
        user_guidelines_version=GUIDELINE_TEMPLATE_VERSION,
        user_guidelines_sha256=hashlib.sha256(scaffold.encode()).hexdigest(),
        agent_system_prompt_sha256=agent_prompt,
        tools_sha256=tools,
    )


def get_info(config: RunConfig) -> Info:
    """Create an Info object for storing run configuration metadata.

    Args:
        config: The run configuration.

    Returns:
        Info object with run metadata.
    """
    user_info = UserInfo(
        implementation=config.user,
        llm=config.llm_user,
        llm_args=config.llm_args_user,
    )
    agent_info = AgentInfo(
        implementation=config.agent,
        llm=config.llm_agent,
        llm_args=config.llm_args_agent,
    )
    environment_info = get_environment_info(config.domain, include_tool_info=False)
    return Info(
        prompts=get_prompt_info(config.domain, config),
        git_commit=get_commit_hash(),
        num_trials=config.num_trials,
        max_steps=config.max_steps,
        max_errors=config.max_errors,
        user_info=user_info,
        agent_info=agent_info,
        environment_info=environment_info,
        seed=config.seed,
        communicate_scoring=config.communicate_scoring,
    )
