# Tasks: Docker Compose OAuth2 Infrastructure

**Input**: Design documents from `/specs/001-docker-compose-setup/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: NOT INCLUDED - Tests are optional and not requested in the specification

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

Multi-service web application structure (from plan.md):
- **Authorization Server**: `authorization-server/src/`
- **Resource Server**: `resource-server/src/`
- **Client App**: `client-app/src/`
- **Database**: `database/init-scripts/`
- **Docker**: Repository root (`docker-compose.yml`, `.env.example`)

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Create project structure and initialize all service directories

- [ ] T001 Create root directory structure (authorization-server/, resource-server/, client-app/, database/)
- [ ] T002 [P] Create authorization-server directory structure (src/, tests/, Dockerfile, requirements.txt, README.md)
- [ ] T003 [P] Create resource-server directory structure (src/, tests/, Dockerfile, requirements.txt, README.md)
- [ ] T004 [P] Create client-app directory structure (src/, tests/, Dockerfile, requirements.txt, README.md)
- [ ] T005 [P] Create database directory structure (init-scripts/, README.md)
- [ ] T006 Create .env.example with all environment variables (DB credentials, ports, JWT keys)
- [ ] T007 Create .gitignore for Python projects and Docker volumes
- [ ] T008 [P] Create authorization-server/requirements.txt (FastAPI, Authlib, SQLAlchemy, psycopg2-binary, python-jose, werkzeug, pydantic)
- [ ] T009 [P] Create resource-server/requirements.txt (FastAPI, python-jose, httpx, pydantic)
- [ ] T010 [P] Create client-app/requirements.txt (FastAPI, jinja2, httpx, pydantic)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Schema & Seed Data

- [ ] T011 Create database/init-scripts/01-schema.sql with all 5 tables (users, oauth2_clients, oauth2_authorization_codes, oauth2_tokens, oauth2_consents)
- [ ] T012 Create database/init-scripts/02-seed-data.sql with test users (alice, bob) and OAuth2 clients (web-client, service-client)

### Authorization Server Foundational Components

- [ ] T013 Create authorization-server/src/config.py (environment config: DB URL, JWT keys, ports, session secret)
- [ ] T014 Create authorization-server/src/logger.py (educational structured logging with JSON format and OAuth2-specific prefixes)
- [ ] T015 Create authorization-server/src/database.py (SQLAlchemy database session management and engine setup)
- [ ] T016 [P] Create authorization-server/src/models.py with User model (SQLAlchemy model with password hashing methods)
- [ ] T017 [P] Create authorization-server/src/models.py with OAuth2Client model (add to same file)
- [ ] T018 [P] Create authorization-server/src/models.py with OAuth2AuthorizationCode model (add to same file)
- [ ] T019 [P] Create authorization-server/src/models.py with OAuth2Token model (add to same file)
- [ ] T020 [P] Create authorization-server/src/models.py with OAuth2Consent model (add to same file)

### Resource Server Foundational Components

- [ ] T021 Create resource-server/src/config.py (environment config: auth server URL, port)
- [ ] T022 Create resource-server/src/logger.py (educational structured logging with JSON format)

### Client App Foundational Components

- [ ] T023 Create client-app/src/config.py (environment config: OAuth2 endpoints, client credentials)
- [ ] T024 Create client-app/src/logger.py (educational structured logging with JSON format)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Core OAuth2 Services Running (Priority: P1) 🎯 MVP

**Goal**: All core OAuth2 services running in containers with health checks so learners can observe how authorization servers, resource servers, and clients interact in a distributed system.

**Independent Test**: Run `docker-compose up` and verify all services are healthy and accessible at their documented ports. Execute health check requests via Kulala in oauth2-flows.http.

### Docker Compose & Orchestration

- [ ] T025 [US1] Create docker-compose.yml with 4 services (db, authorization-server, resource-server, client-app) with health checks, networks, and dependencies
- [ ] T026 [US1] Add PostgreSQL service to docker-compose.yml (port 5432, persistent volume, health check, init scripts mount)
- [ ] T027 [US1] Add authorization-server service to docker-compose.yml (port 9000, depends_on db, environment variables, health check)
- [ ] T028 [US1] Add resource-server service to docker-compose.yml (port 9001, depends_on authorization-server, environment variables, health check)
- [ ] T029 [US1] Add client-app service to docker-compose.yml (port 9002, depends_on authorization-server, environment variables, health check)

### Authorization Server Dockerization & Health

- [ ] T030 [P] [US1] Create authorization-server/Dockerfile (Python 3.11, install dependencies, copy src/, expose port 9000, CMD uvicorn)
- [ ] T031 [US1] Create authorization-server/src/main.py with FastAPI app initialization, database connection, and health endpoint (GET /health)
- [ ] T032 [US1] Add database initialization logic to authorization-server/src/main.py startup event (create tables if not exist)

### Resource Server Dockerization & Health

- [ ] T033 [P] [US1] Create resource-server/Dockerfile (Python 3.11, install dependencies, copy src/, expose port 9001, CMD uvicorn)
- [ ] T034 [US1] Create resource-server/src/main.py with FastAPI app initialization and health endpoint (GET /health)

### Client App Dockerization & Health

- [ ] T035 [P] [US1] Create client-app/Dockerfile (Python 3.11, install dependencies, copy src/, expose port 9002, CMD uvicorn)
- [ ] T036 [US1] Create client-app/src/main.py with FastAPI app initialization and health endpoint (GET /health)

### Documentation for US1

- [ ] T037 [US1] Create README.md at repository root with quick start guide (docker-compose up, health checks, architecture overview)
- [ ] T038 [P] [US1] Create authorization-server/README.md with service-specific documentation
- [ ] T039 [P] [US1] Create resource-server/README.md with service-specific documentation
- [ ] T040 [P] [US1] Create client-app/README.md with service-specific documentation
- [ ] T041 [P] [US1] Create database/README.md with schema documentation

**Checkpoint**: At this point, User Story 1 should be fully functional - all services start with `docker-compose up`, show healthy status in `docker-compose ps`, and respond to health checks.

---

## Phase 4: User Story 2 - Kulala-Based OAuth2 Testing (Priority: P2)

**Goal**: Enable learners to test OAuth2 flows exclusively using Kulala in Neovim with .http files and OAuth2 configurations, learning OAuth2 from terminal without switching to browser UIs or manual cURL commands.

**Independent Test**: Execute .http files in Neovim with Kulala plugin and http-client.env.json OAuth2 configs. Verify client credentials flow and authorization code flow work end-to-end.

### Authorization Server - User Authentication & Session Management

- [ ] T042 [US2] Create authorization-server/src/auth.py with user authentication functions (login, session validation, password verification)
- [ ] T043 [US2] Add POST /login endpoint to authorization-server/src/main.py (authenticate user, set HttpOnly session cookie, educational logging about session cookies)
- [ ] T044 [US2] Add session middleware to authorization-server/src/main.py (validate session cookie for protected endpoints)

### Authorization Server - OAuth2 Core Endpoints

- [ ] T045 [US2] Create authorization-server/src/oauth2.py with Authlib OAuth2 provider setup and configuration
- [ ] T046 [US2] Add GET /oauth/authorize endpoint to authorization-server/src/oauth2.py (validate client, check session, create authorization code with PKCE support, educational logging)
- [ ] T047 [US2] Add POST /oauth/token endpoint to authorization-server/src/oauth2.py (handle authorization_code grant, client_credentials grant, refresh_token grant, JWT generation with RS256, educational logging)
- [ ] T048 [US2] Add POST /oauth/introspect endpoint to authorization-server/src/oauth2.py (validate access token, return token metadata, educational logging)
- [ ] T049 [US2] Add POST /oauth/revoke endpoint to authorization-server/src/oauth2.py (revoke access token or refresh token, educational logging)

### Authorization Server - JWT Token Generation

- [ ] T050 [US2] Add JWT token generation utilities to authorization-server/src/oauth2.py (RS256 signing, claims: sub, aud, scope, exp, iat, client_id)
- [ ] T051 [US2] Generate RSA key pair for JWT signing and add to .env.example (private key for signing, public key for validation)

### Resource Server - Token Validation & Protected Endpoints

- [ ] T052 [US2] Create resource-server/src/auth.py with JWT token validation middleware (verify RS256 signature, check expiration, extract claims, educational logging)
- [ ] T053 [US2] Create resource-server/src/api.py with protected endpoints (GET /api/profile requires profile scope, GET /api/email requires email scope, GET /api/public requires any valid token)
- [ ] T054 [US2] Add protected endpoints to resource-server/src/main.py (mount api.py routes with authentication middleware)

### Client App - OAuth2 Callback Handler

- [ ] T055 [US2] Create client-app/src/templates/ directory and minimal HTML template for callback page
- [ ] T056 [US2] Add GET /callback endpoint to client-app/src/main.py (receive authorization code, display code for Kulala, educational logging)

### Kulala Testing Files (Already in contracts/ - Verify & Update if Needed)

- [ ] T057 [US2] Verify specs/001-docker-compose-setup/contracts/http-client.env.json has correct OAuth2 configurations (client-credentials, authorization-code, authorization-code-profile-only)
- [ ] T058 [US2] Verify specs/001-docker-compose-setup/contracts/oauth2-flows.http has all test scenarios (health checks, client credentials flow, authorization code flow, different scopes, error scenarios)

**Checkpoint**: At this point, User Story 2 should be fully functional - learners can execute OAuth2 flows from Neovim using Kulala, obtain tokens automatically, and call protected APIs without manual token management.

---

## Phase 5: User Story 3 - Observable OAuth2 Flow Logging (Priority: P3)

**Goal**: Provide verbose logging showing OAuth2 token requests, validations, and responses across services so learners can see the protocol in action and understand each step.

**Independent Test**: Initiate OAuth2 flows and observe step-by-step logs from authorization server, client, and resource server with educational prefixes and structured JSON output.

### Authorization Server - Educational Logging Enhancement

- [ ] T059 [P] [US3] Enhance authorization-server/src/oauth2.py logging for authorization requests (log client_id, scope, PKCE details, redirect_uri with [OAUTH2_FLOW] prefix)
- [ ] T060 [P] [US3] Enhance authorization-server/src/oauth2.py logging for token issuance (log grant type, client_id, user_id, scopes granted, token expiration with [TOKEN_ISSUED] prefix)
- [ ] T061 [P] [US3] Enhance authorization-server/src/oauth2.py logging for PKCE validation (log code_challenge, code_verifier verification with [PKCE_VERIFIED] prefix)
- [ ] T062 [P] [US3] Enhance authorization-server/src/auth.py logging for user authentication (log username, authentication success/failure with [USER_AUTH] prefix)
- [ ] T063 [P] [US3] Enhance authorization-server/src/oauth2.py logging for consent decisions (log user_id, client_id, granted scopes with [CONSENT] prefix)

### Resource Server - Educational Logging Enhancement

- [ ] T064 [P] [US3] Enhance resource-server/src/auth.py logging for token validation (log token validation success/failure, claims extracted, expiration check with [TOKEN_VALIDATED] prefix)
- [ ] T065 [P] [US3] Enhance resource-server/src/api.py logging for scope enforcement (log required scope, actual scope, access decision with [SCOPE_ENFORCED] prefix)
- [ ] T066 [P] [US3] Enhance resource-server/src/api.py logging for resource access (log endpoint, user_id, client_id with [RESOURCE_ACCESS] prefix)

### Client App - Educational Logging Enhancement

- [ ] T067 [P] [US3] Enhance client-app/src/main.py logging for callback handling (log authorization code received, exchange details with [CLIENT_CALLBACK] prefix)

### Authorization Server - Client Authentication Logging

- [ ] T068 [US3] Add client authentication logging to authorization-server/src/oauth2.py (log client_id verification, client_secret validation with [CLIENT_AUTH] prefix)

**Checkpoint**: At this point, User Story 3 should be fully functional - learners can observe real-time educational logs with clear prefixes showing OAuth2 protocol steps, token lifecycle, and security validations across all services.

---

## Phase 6: User Story 4 - Persistent Storage for Learning Sessions (Priority: P4)

**Goal**: Enable database data to persist between container restarts so learners can pause/resume learning sessions without losing user accounts, registered clients, or issued tokens.

**Independent Test**: Create data (users, tokens), restart containers with `docker-compose down && docker-compose up`, and verify data still exists by querying database or executing OAuth2 flows with existing tokens.

### Docker Compose Volume Configuration

- [ ] T069 [US4] Add named volume for PostgreSQL data to docker-compose.yml (postgres-data volume mapped to /var/lib/postgresql/data)
- [ ] T070 [US4] Add volume declaration section to docker-compose.yml (define postgres-data as named volume)
- [ ] T071 [US4] Update .gitignore to exclude docker volumes directory

### Database Persistence Verification

- [ ] T072 [US4] Add database connection retry logic to authorization-server/src/database.py (handle container restart scenarios gracefully)
- [ ] T073 [US4] Update README.md with data persistence documentation (how to reset database with docker-compose down -v, how to backup/restore)

**Checkpoint**: At this point, User Story 4 should be fully functional - data persists across container restarts, learners can pause and resume learning sessions, and database initialization only runs on first startup.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final documentation

- [ ] T074 [P] Add error handling across all authorization-server endpoints (proper HTTP status codes, OAuth2 error responses)
- [ ] T075 [P] Add error handling across all resource-server endpoints (401 Unauthorized, 403 Forbidden with clear messages)
- [ ] T076 [P] Add environment variable validation on startup for all services (fail fast if required config missing)
- [ ] T077 [P] Update authorization-server/README.md with endpoint documentation and configuration details
- [ ] T078 [P] Update resource-server/README.md with API documentation and scope requirements
- [ ] T079 [P] Update client-app/README.md with callback handler documentation
- [ ] T080 Copy specs/001-docker-compose-setup/quickstart.md to repository root as QUICKSTART.md
- [ ] T081 Validate QUICKSTART.md instructions by following step-by-step (start services, execute Kulala flows, observe logs)
- [ ] T082 Add CONTRIBUTING.md with development workflow (how to add new scopes, new endpoints, new clients)
- [ ] T083 [P] Add logging format documentation to each service README (explain log prefixes and structured JSON format)
- [ ] T084 Final validation: Execute all oauth2-flows.http scenarios and verify responses match expected behavior

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 (Core Services) can start after Foundational
  - US2 (Kulala Testing) DEPENDS ON US1 completion (needs running services)
  - US3 (Logging) can enhance US1+US2 in parallel (adds logging to existing code)
  - US4 (Persistence) can start after US1 (enhances docker-compose.yml)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: DEPENDS ON User Story 1 completion (needs running services with health endpoints)
- **User Story 3 (P3)**: Can start after User Story 2 completion (enhances existing OAuth2 implementation with logging)
- **User Story 4 (P4)**: Can start after User Story 1 completion (enhances docker-compose.yml from US1)

### Within Each User Story

**User Story 1**:
1. Docker Compose structure first (T025-T029)
2. All Dockerfiles can run in parallel (T030, T033, T035)
3. FastAPI apps with health endpoints (T031, T034, T036)
4. Documentation in parallel (T037-T041)

**User Story 2**:
1. User authentication & session (T042-T044)
2. OAuth2 core endpoints can proceed after auth (T045-T051)
3. Resource server token validation (T052-T054)
4. Client app callback handler (T055-T056)
5. Verify Kulala files (T057-T058)

**User Story 3**:
- All logging enhancements marked [P] can run in parallel within each service
- Authorization server logging (T059-T063, T068)
- Resource server logging (T064-T066)
- Client app logging (T067)

**User Story 4**:
1. Volume configuration first (T069-T070)
2. Supporting updates (T071-T073)

### Parallel Opportunities

**Setup Phase (Phase 1)**:
- T002, T003, T004, T005 (service directory structures)
- T008, T009, T010 (requirements.txt files)

**Foundational Phase (Phase 2)**:
- T016-T020 (all SQLAlchemy models in authorization-server/src/models.py)

**User Story 1**:
- T030, T033, T035 (all Dockerfiles)
- T038, T039, T040, T041 (service READMEs)

**User Story 2**:
- T052-T054 (resource server components - can develop in parallel with late-stage auth server work)
- T055-T056 (client app callback - can develop in parallel)

**User Story 3**:
- T059-T063 (authorization server logging enhancements)
- T064-T066 (resource server logging enhancements)
- T067 (client app logging)

**Polish Phase (Phase 7)**:
- T074, T075, T076, T077, T078, T079, T083 (all marked [P])

---

## Parallel Example: User Story 1 - Dockerfiles

```bash
# Launch all Dockerfile creation tasks together:
Task T030: "Create authorization-server/Dockerfile"
Task T033: "Create resource-server/Dockerfile"  
Task T035: "Create client-app/Dockerfile"
```

## Parallel Example: User Story 3 - Authorization Server Logging

```bash
# Launch all authorization server logging enhancements together:
Task T059: "Enhance logging for authorization requests"
Task T060: "Enhance logging for token issuance"
Task T061: "Enhance logging for PKCE validation"
Task T062: "Enhance logging for user authentication"
Task T063: "Enhance logging for consent decisions"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T010)
2. Complete Phase 2: Foundational (T011-T024) - CRITICAL
3. Complete Phase 3: User Story 1 (T025-T041)
4. **STOP and VALIDATE**: Test health checks with `docker-compose up` and `docker-compose ps`
5. Deploy/demo infrastructure running

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP: Infrastructure running!)
3. Add User Story 2 → Test independently → Deploy/Demo (OAuth2 flows working via Kulala!)
4. Add User Story 3 → Test independently → Deploy/Demo (Educational logging visible!)
5. Add User Story 4 → Test independently → Deploy/Demo (Persistence enabled!)
6. Polish Phase → Production-ready learning platform

### Recommended Order for Solo Developer

1. Phase 1: Setup (1 hour)
2. Phase 2: Foundational (3 hours - database schema, models, config)
3. Phase 3: US1 (4 hours - docker-compose, health endpoints, basic services)
4. **Validate MVP** - All services running and healthy
5. Phase 4: US2 (8 hours - OAuth2 implementation, token flows, Kulala integration)
6. **Validate OAuth2** - Execute all flows via Kulala successfully
7. Phase 5: US3 (2 hours - enhance logging across services)
8. Phase 6: US4 (1 hour - add persistence)
9. Phase 7: Polish (2 hours - documentation, error handling, final validation)

**Total Estimated Time**: ~21 hours for complete implementation

---

## Notes

- [P] tasks = different files or independent components, no dependencies
- [Story] label maps task to specific user story for traceability (US1, US2, US3, US4)
- User Story 2 DEPENDS ON User Story 1 (needs running services)
- User Story 3 can run in parallel with US4 after US2 (both enhance existing code)
- Authorization server is the most complex service (authentication, OAuth2, token generation)
- Resource server is simpler (token validation, protected endpoints)
- Client app is minimal (callback handler only - Kulala does the heavy lifting)
- Database seed data creates hardcoded credentials (web-client/web-secret, service-client/service-secret) per plan.md
- Session cookies used ONLY for auth server login UX, NOT for API authentication (OAuth2 tokens only)
- Commit after each logical group of tasks
- Stop at any checkpoint to validate story independently
- All Kulala testing files already exist in contracts/ - verify and update if needed rather than recreate
