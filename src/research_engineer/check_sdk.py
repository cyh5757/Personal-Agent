from importlib.metadata import PackageNotFoundError, version
from inspect import signature


def main() -> None:
    try:
        installed = version("deepagents")
    except PackageNotFoundError:
        raise SystemExit("deepagents is missing. Install the project with the agent extra.") from None

    from deepagents import create_deep_agent

    signature(create_deep_agent).bind_partial(
        model="unused", system_prompt="unused", tools=[], subagents=[], response_format=None,
    )
    print(f"deepagents {installed}: create_deep_agent keyword contract verified")


if __name__ == "__main__":
    main()
