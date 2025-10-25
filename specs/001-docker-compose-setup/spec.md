# Feature Specification: Docker Compose OAuth2 Infrastructure

**Feature Branch**: `001-docker-compose-setup`  
**Created**: 2025-10-25  
**Status**: Draft  
**Input**: User description: "implement docker-compose at a high level and describe the services that we will create"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core OAuth2 Services Running (Priority: P1)

As a learner, I need all core OAuth2 services running in containers so I can observe how authorization servers, resource servers, and clients interact in a distributed system.

**Why this priority**: Foundation for all OAuth2 learning - without running services, no flows can be demonstrated.

**Independent Test**: Can be fully tested by running `docker-compose up` and verifying all services are healthy and accessible at their documented ports. Delivers a working multi-service OAuth2 environment.

**Acceptance Scenarios**:

1. **Given** docker-compose.yml is configured, **When** user runs `docker-compose up`, **Then** all services start without errors and show healthy status
2. **Given** all services are running, **When** user runs `docker-compose ps`, **Then** authorization server, resource server, client app, and database all show "Up" status
3. **Given** services are running, **When** user accesses each service's health endpoint, **Then** each service returns HTTP 200 with status information

---

### User Story 2 - Kulala-Based OAuth2 Testing (Priority: P2)

As a learner, I need to test OAuth2 flows exclusively using Kulala in Neovim with .http files and OAuth2 configurations, so I can learn OAuth2 from my terminal without switching to browser UIs or manual cURL commands.

**Why this priority**: Streamlined terminal-based workflow enables efficient learning - Kulala handles OAuth2 complexity (PKCE generation, token management) automatically while providing full visibility into protocol steps.

**Independent Test**: Can be fully tested by executing .http files in Neovim with Kulala plugin and http-client.env.json OAuth2 configs. Delivers complete OAuth2 testing capability from Neovim.

**Acceptance Scenarios**:

1. **Given** services are running, **When** learner opens oauth2-flows.http in Neovim with Kulala, **Then** they can execute all OAuth2 flows without leaving their editor
2. **Given** learner wants to test client credentials flow, **When** they execute request with `{{$auth.token("client-credentials")}}`, **Then** Kulala automatically authenticates and injects token
3. **Given** learner wants to test authorization code flow, **When** they press `<leader>Ru` and select auth config, **Then** Kulala opens browser, handles PKCE, exchanges code, and stores tokens automatically
4. **Given** learner executes protected API requests, **When** access token expires, **Then** Kulala automatically refreshes token using refresh token without manual intervention
5. **Given** learner executes requests, **When** they toggle response view, **Then** they see formatted responses with headers and body for learning

---

### User Story 3 - Observable OAuth2 Flow Logging (Priority: P3)

As a learner, I need verbose logging showing OAuth2 token requests, validations, and responses across services, so I can see the protocol in action and understand each step.

**Why this priority**: Observability is key to learning - seeing logs makes abstract OAuth2 concepts concrete.

**Independent Test**: Can be fully tested by initiating an OAuth2 flow and observing step-by-step logs from authorization server, client, and resource server. Delivers real-time learning feedback.

**Acceptance Scenarios**:

1. **Given** all services are running, **When** learner views `docker-compose logs -f`, **Then** they see timestamped, labeled logs from each service
2. **Given** learner initiates an authorization request, **When** they observe logs, **Then** they see the authorization request details, token generation, and token claims (excluding secrets)
3. **Given** client makes an API request with token, **When** learner observes logs, **Then** they see token validation logs from resource server showing success/failure

---

### User Story 4 - Persistent Storage for Learning Sessions (Priority: P4)

As a learner, I need database data to persist between container restarts so I can pause/resume learning sessions without losing user accounts, registered clients, or issued tokens.

**Why this priority**: Convenience feature - enables multi-session learning but not critical for initial setup.

**Independent Test**: Can be fully tested by creating data (users, tokens), restarting containers with `docker-compose down && docker-compose up`, and verifying data still exists. Delivers session persistence.

**Acceptance Scenarios**:

1. **Given** learner creates a user account, **When** they restart containers, **Then** the user account still exists
2. **Given** learner registers an OAuth2 client, **When** they stop and start services, **Then** client registration persists with same client_id and credentials
3. **Given** database volume is configured, **When** containers are removed and recreated, **Then** all data remains intact

---

### Edge Cases

- What happens when database container fails to start? (Other services should wait/retry, clear error logs)
- How does system handle port conflicts? (Document required ports, provide error guidance)
- What happens when environment variables are missing? (Services fail fast with clear error messages indicating missing config)
- How are container startup dependencies managed? (Use depends_on with health checks to ensure correct startup order)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST define four core services in docker-compose.yml: authorization server, resource server, client application, database
- **FR-002**: System MUST configure explicit Docker networks for service communication with descriptive names
- **FR-003**: System MUST define health checks for all services to ensure proper startup order
- **FR-004**: System MUST expose each service on documented host ports for learner access and testing
- **FR-005**: System MUST configure database with persistent volume for data retention across restarts
- **FR-006**: System MUST provide environment variables for all service configuration (no hardcoded secrets)
- **FR-007**: System MUST enable verbose logging from all services showing OAuth2 flow details
- **FR-008**: System MUST use meaningful container names reflecting each service's OAuth2 role
- **FR-009**: System MUST define service dependencies to ensure database starts before dependent services
- **FR-010**: Main README MUST document how to start, stop, view logs, and test OAuth2 flows exclusively using Kulala in Neovim
- **FR-011**: System MUST provide .http files with Kulala-compatible OAuth2 configurations (http-client.env.json) for all flows
- **FR-012**: System MUST configure Kulala OAuth2 authentication for client credentials and authorization code (with PKCE) grant types
- **FR-013**: Client Application MUST provide minimal OAuth2 callback handler for authorization code flow (browser consent page only)

### Key Entities

- **Authorization Server**: Issues OAuth2 access tokens and refresh tokens; handles authorization endpoints and token endpoints; manages client registrations and user consent
- **Resource Server**: Protected API that validates OAuth2 tokens; serves protected resources; demonstrates token-based access control
- **Client Application**: Minimal OAuth2 callback handler for authorization code flow; receives authorization codes and displays them for Kulala to exchange
- **Database**: Stores user accounts, client registrations, issued tokens, and consent records; provides persistence layer for all OAuth2 state

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Learner can start entire OAuth2 infrastructure with single `docker-compose up` command in under 30 seconds
- **SC-002**: All four services achieve healthy status within 10 seconds of startup
- **SC-003**: Learner can view real-time logs from all services simultaneously to observe OAuth2 flows
- **SC-004**: Learner can execute all OAuth2 flows (client credentials, authorization code with PKCE) from Neovim using Kulala without manual token management
- **SC-007**: Kulala OAuth2 configurations in http-client.env.json enable automatic token acquisition, refresh, and injection for all protected API requests
- **SC-005**: Data persists across container restarts without requiring manual backup/restore steps
- **SC-006**: System clearly indicates service roles through container names and documentation visible in `docker-compose ps` output

## Assumptions

- Docker and docker-compose are installed on learner's machine (prerequisites documented in README)
- Neovim with Kulala plugin installed for OAuth2 testing (installation instructions in quickstart.md)
- Learner has basic command-line familiarity for running docker-compose commands
- Initial implementation uses HTTP for simplicity; HTTPS/TLS will be added in future stories as learner progresses
- Database schema initialization handled automatically on first startup via init scripts
- Services run on standard ports (configurable via environment variables if conflicts occur)
- Educational value prioritized over production-grade error handling and resilience patterns
- All OAuth2 testing done via Kulala .http files - client app only provides minimal callback handler for auth code flow
- Kulala handles all OAuth2 complexity: PKCE generation, code exchange, token storage, automatic refresh
- Authorization server sets HttpOnly session cookies upon user login for better UX (user logs in once per browser session, not per authorization request); session cookies are NOT used for API authentication - only OAuth2 access tokens authenticate protected API requests
- Database seed scripts create OAuth2 clients with hardcoded, human-readable credentials for learning (e.g., client_id='web-client', client_secret='web-secret'); authorization server code includes methods to generate random credentials for optional dynamic client registration (future enhancement)
