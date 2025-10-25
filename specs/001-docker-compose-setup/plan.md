# Implementation Plan: Docker Compose OAuth2 Infrastructure

**Branch**: `001-docker-compose-setup` | **Date**: 2025-10-25 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-docker-compose-setup/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a Docker Compose-based OAuth2 learning platform with four core services (authorization server, resource server, client app, database) that enables learners to observe and experiment with OAuth2 flows through verbose logging and clear documentation.

**Technical Approach**: Python 3.11 + FastAPI + Authlib for all three application services, PostgreSQL 15 for data persistence, JWT tokens with RS256 signing for observability, comprehensive educational logging with structured JSON output, and Docker Compose orchestration with health checks and dependency management.

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: FastAPI 0.104+, Authlib 1.3+, SQLAlchemy 2.0+, Pydantic 2.0+, python-jose (JWT), psycopg2-binary (PostgreSQL driver)  
**Storage**: PostgreSQL 15 with persistent Docker volume; 5 tables (users, oauth2_clients, oauth2_authorization_codes, oauth2_tokens, oauth2_consents)  
**Testing**: pytest with coverage plugin, httpx for async testing, pytest-asyncio  
**Target Platform**: Linux containers (Docker/Docker Compose); services run on ports 9000-9002, database on 5432  
**Project Type**: Web application (backend-only initially; three separate FastAPI services communicating via HTTP/REST)  
**Performance Goals**: Educational project - no hard performance requirements; prioritize code clarity and verbose logging over optimization  
**Constraints**: HTTP initially (HTTPS in future iteration); JWT tokens with RS256 for observability; PKCE required for public clients  
**Scale/Scope**: Learning platform for 1-5 concurrent users; ~2000 LOC total; 22 API endpoints across three services; 5 database tables

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Status**: ✅ PASS - No constitution file exists yet; this is the first feature establishing project standards.

**Notes**: 
- This feature will establish initial patterns for service architecture, logging, and testing
- Future features should reference patterns established here as project conventions
- If constitution file is created later, this feature's implementation will serve as baseline examples

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
# Docker Compose OAuth2 Infrastructure - Multi-Service Web Application

docker-compose.yml       # Orchestration: 4 services (auth server, resource server, client app, db)
.env.example             # Template for environment variables (secrets, ports, DB credentials)
README.md                # Quick start guide and architecture overview

authorization-server/
├── src/
│   ├── main.py          # FastAPI app entry point
│   ├── config.py        # Environment config (ports, DB, JWT keys)
│   ├── models.py        # SQLAlchemy models (users, clients, tokens, codes, consents)
│   ├── auth.py          # User authentication logic
│   ├── oauth2.py        # OAuth2 endpoints (authorize, token, introspect, revoke)
│   ├── database.py      # Database session management
│   └── logger.py        # Educational structured logging
├── tests/
│   ├── unit/            # Unit tests for auth logic, token generation
│   ├── integration/     # OAuth2 flow tests
│   └── conftest.py      # Pytest fixtures (test client, test DB)
├── Dockerfile
├── requirements.txt
└── README.md            # Service-specific documentation

resource-server/
├── src/
│   ├── main.py          # FastAPI app entry point
│   ├── config.py        # Environment config (auth server URL, port)
│   ├── auth.py          # Token validation middleware
│   ├── api.py           # Protected endpoints (profile, email, public)
│   └── logger.py        # Educational structured logging
├── tests/
│   ├── unit/            # Token validation tests
│   └── integration/     # Scope enforcement tests
├── Dockerfile
├── requirements.txt
└── README.md

client-app/
├── src/
│   ├── main.py          # FastAPI app entry point
│   ├── config.py        # Environment config (OAuth2 endpoints, client credentials)
│   ├── flows.py         # OAuth2 flow implementations (auth code, PKCE, client creds)
│   ├── storage.py       # In-memory token storage (sessions)
│   ├── templates/       # Jinja2 HTML templates (login redirect, callback, dashboard)
│   └── logger.py        # Educational structured logging
├── tests/
│   ├── unit/            # PKCE generation tests
│   └── integration/     # End-to-end flow tests
├── Dockerfile
├── requirements.txt
└── README.md

database/
├── init-scripts/
│   ├── 01-schema.sql    # Table creation
│   └── 02-seed-data.sql # Test users and OAuth2 clients
└── README.md

shared/                  # Shared utilities (if needed)
└── logging.py           # Common logging format definitions
```

**Structure Decision**: Multi-service web application with three separate FastAPI backend services. Each service is containerized independently with its own Dockerfile, dependencies, and tests. Services communicate via HTTP REST APIs using OAuth2 tokens. PostgreSQL database is shared by authorization and resource servers. Docker Compose manages orchestration, networking, and service dependencies. This structure mirrors production OAuth2 architectures where authorization, resources, and clients are separate systems, providing authentic learning experience.

## Key Technical Decisions

### Session Cookie Strategy for Authorization Server

**Decision**: Authorization server sets HttpOnly session cookies upon user login at `/login` endpoint.

**Rationale**: 
- **Better UX**: User logs in once per browser session, not once per OAuth2 authorization request
- **Clear separation**: Session cookies handle auth server login state; OAuth2 access tokens handle API authentication
- **Educational clarity**: Demonstrates difference between session-based authentication (traditional web) and token-based authentication (OAuth2 APIs)

**Implementation**:
- Session cookie attributes: `HttpOnly`, `SameSite=Lax`, `Secure=false` (HTTP mode), 1-hour expiration
- Session validates user identity for authorization endpoint consent page
- Session cookies NOT used for resource server API authentication (only OAuth2 Bearer tokens)
- Educational logging at `/login` endpoint explains session cookie purpose and security attributes

**Documented in**: `research.md` (Session Cookie Strategy section), `authorization-server.md` (`POST /login` endpoint), `spec.md` (assumptions)

### Client Credential Strategy

**Decision**: Use hardcoded, human-readable client credentials in database seed data for learning simplicity.

**Rationale**:
- **Learning first**: Hardcoded credentials (`web-client`/`web-secret`, `service-client`/`service-secret`) are easy to remember and type
- **Observable in code**: Learners can see credential generation methods in codebase for educational value
- **Future extensibility**: Random generation methods remain in code for optional dynamic client registration endpoint

**Implementation**:
- Seed data creates two OAuth2 clients: `web-client` (authorization code flow) and `service-client` (client credentials flow)
- Authorization server includes credential generation utilities for future use
- Kulala `.http` files reference these known credentials in `http-client.env.json`

**Documented in**: `data-model.md` (sample client records), `spec.md` (assumptions), `http-client.env.json` (OAuth2 configs)

---

## Complexity Tracking

**No violations** - Constitution file does not exist yet; this is the foundational feature.
