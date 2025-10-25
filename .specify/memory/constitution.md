<!-- 
Sync Impact Report:
Version change: N/A → 1.0.0
New constitution created for OAuth2 Learning Infrastructure
Principles defined:
  1. Docker-First Development
  2. Educational Clarity
  3. Security by Default
  4. Service Isolation
Templates requiring updates: ⚠ pending (will be updated in first feature)
-->

# OAuth2 Learning Infrastructure Constitution

## Core Principles

### I. Docker-First Development

All services MUST run in Docker containers with docker-compose orchestration. Each service MUST have:
- Isolated container with single responsibility
- Health checks defined
- Clear port mappings documented
- Volume mounts for persistence where needed
- Environment variable configuration

**Rationale**: Ensures consistent development/learning environment across machines and demonstrates production-like deployment patterns.

### II. Educational Clarity

Code and configuration MUST prioritize learning over production optimization. This means:
- Verbose logging to show OAuth2 flows in action
- Clear comments explaining OAuth2 concepts (exception to no-comments rule)
- Step-by-step flow documentation in docker-compose logs
- Example requests/responses preserved as documentation
- Named services reflecting their OAuth2 role (auth-server, resource-server, client-app)

**Rationale**: Primary goal is learning OAuth2 flows, not building production systems.

### III. Security by Default

All OAuth2 implementations MUST follow security best practices:
- HTTPS/TLS in production-like scenarios (use self-signed certs for local)
- Secrets in environment variables, never hardcoded
- PKCE for authorization code flow
- Token expiration and refresh token rotation
- CORS configured explicitly

**Rationale**: Learning correct patterns prevents security anti-patterns from being practiced.

### IV. Service Isolation

Each OAuth2 component runs as separate service:
- Authorization Server (issues tokens)
- Resource Server (API protected by tokens)
- Client Application (requests tokens, calls APIs)
- Database (stores tokens, users, consents)

Services communicate via HTTP APIs only, no shared filesystems or direct DB access between services.

**Rationale**: Demonstrates realistic distributed OAuth2 architecture and service boundaries.

### V. Observable Flows

Token lifecycle and OAuth2 flows MUST be observable:
- All token issuance logged with claims (excluding secrets)
- Authorization requests/responses logged
- Token validation attempts logged
- Centralized logging via docker-compose logs or ELK stack

**Rationale**: Understanding OAuth2 requires seeing the flow in action; observability is teaching tool.

## Development Standards

### Docker Compose Requirements

- All services defined in single `docker-compose.yml`
- Development overrides in `docker-compose.override.yml`
- Networks explicitly named and documented
- Services use meaningful container names
- README explains how to start/stop/inspect each service

### Documentation Requirements

Every service MUST have:
- README explaining its OAuth2 role
- Example requests with curl/httpie commands
- Environment variable documentation
- OAuth2 flow diagrams showing where this service fits

### Testing Approach

Testing focuses on demonstrating flows:
- Integration tests showing full OAuth2 flows (authorization code, client credentials, etc.)
- Scripts to simulate client applications
- Postman/Thunder Client collections for manual testing
- Unit tests for token validation logic

## Governance

This constitution guides all development in the OAuth2 learning infrastructure. The goal is education, so clarity trumps optimization.

All changes MUST maintain the educational value and security foundations. When production patterns conflict with learning clarity, choose clarity.

**Version**: 1.0.0 | **Ratified**: 2025-10-25 | **Last Amended**: 2025-10-25
