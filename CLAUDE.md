# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A minimal Python CLI application using uv as the package manager.

## Commands

```bash
# Run the CLI
uv run hello-cli

# Run the main module directly
uv run python main.py

# Install dependencies
uv sync

# Add a dependency
uv add <package>

# Add a dev dependency
uv add --dev <package>
```

## Architecture

- **main.py**: Entry point containing the `main()` function
- **pyproject.toml**: Project configuration with a CLI script entry point (`hello-cli = "main:main"`)
- **uv**: Package and dependency manager (lock file: uv.lock)
- **Python 3.13**: Required version (specified in .python-version and pyproject.toml)
