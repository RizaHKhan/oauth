# Agent Guidelines

## SpecKit Commands (Feature Development Workflow)
- `/speckit.specify <description>` - Create spec.md from feature description (auto-creates branch, validates quality)
- `/speckit.clarify` - Interactive Q&A to resolve ambiguities in spec.md (max 5 questions)
- `/speckit.plan` - Generate technical plan: research.md, data-model.md, contracts/, quickstart.md
- `/speckit.tasks` - Generate tasks.md organized by user story with dependency graph
- `/speckit.checklist <type>` - Generate requirements quality checklist (ux, api, security, etc.)
- `/speckit.analyze` - Cross-artifact consistency analysis (spec/plan/tasks)
- `/speckit.implement` - Execute tasks.md with checklist validation gates
- `/speckit.constitution` - Update project constitution (.specify/memory/constitution.md)

## Build/Lint/Test Commands
- Build: TBD (check package.json, Makefile, or pyproject.toml)
- Lint: TBD (e.g., `npm run lint`, `ruff check .`, `golangci-lint run`)
- Type check: TBD (e.g., `npm run typecheck`, `mypy .`, `tsc --noEmit`)
- Test all: TBD (e.g., `npm test`, `pytest`, `go test ./...`)
- Test single: TBD (e.g., `npm test -- <file>`, `pytest <file>::<test>`, `go test -run <name>`)

## Code Style
- **NO COMMENTS** unless explicitly requested
- Follow existing patterns: check neighboring files for conventions
- Imports: group by standard library, third-party, local (verify existing order)
- Naming: follow language conventions (camelCase for JS/TS, snake_case for Python, etc.)
- Types: use strict typing where available
- Error handling: check existing patterns for consistency
- Security: never expose secrets, API keys, or sensitive data

## Workflow
1. Search codebase to understand existing patterns before making changes
2. Run linter and type checker after implementation
3. Never commit unless explicitly asked
