# Copilot Instructions for FinTrack Expense Splitting

## Technology Stack Declaration
- Use the repository's existing stack whenever possible.
- If the codebase is not explicit, assume a modern fintech stack with:
  - Backend: Python or TypeScript/Node.js
  - Frontend: React or another component-based web UI framework
  - Data store: PostgreSQL or another relational database with strong ACID guarantees
  - Deployment: Docker-compatible containers and CI/CD pipelines
- Prefer stable, well-supported libraries and avoid experimental packages unless explicitly requested.

## Architecture Conventions
- Keep business logic separate from transport and persistence layers.
- Follow a modular, service-oriented structure: domain models, services/use cases, repositories, controllers/routes.
- Design APIs and components with clear input/output contracts and avoid hidden side effects.
- Favor explicit boundaries for money-related flows, user identity, authorization, and external integrations.
- Use consistent folder structure and naming to make the codebase easy to navigate.

## Coding Standards
### Naming
- Use descriptive, domain-oriented names for functions, classes, variables, and modules.
- Prefer `camelCase` for variables and functions in JavaScript/TypeScript, and `snake_case` for Python.
- Use singular nouns for entities and clear verbs for actions.
- Avoid abbreviations unless they are standard, well-understood terms.

### Type Annotations
- Use type annotations consistently in typed languages.
- For TypeScript, prefer explicit interfaces and union types over `any`.
- For Python, use type hints and `typing` constructs to document data shapes and function contracts.
- Validate external inputs at the boundaries and do not rely solely on inferred types.

### Logging
- Add structured, meaningful logs for important events, errors, and security-relevant operations.
- Do not log secrets, personal financial information, or full payment data.
- Use different log levels appropriately: `debug` for development insight, `info` for normal operations, `warn` for recoverable issues, `error` for failures.
- Include identifiers such as request IDs, user IDs, and transaction references when logging operational context.

## Security Rules
- Never hard-code credentials, API keys, or secrets in source files.
- Treat all external inputs as untrusted: validate, sanitize, and enforce strict schema rules.
- Enforce least privilege for data access and avoid exposing sensitive fields in APIs.
- Use secure defaults for cryptography, password handling, and session management.
- Prefer parameterized queries or ORM protections over manual SQL string construction.
- Avoid insecure patterns such as inline evaluation, unsafe deserialization, or broad network access.

## Testing Expectations
- Write automated tests for business logic, validation rules, authorization checks, and data transformations.
- Prefer unit tests for isolated logic and integration tests for payment flows or database interactions.
- Ensure tests are deterministic and do not depend on external services unless they are mocked or sandboxed.
- Include coverage for edge cases, error handling, and security-sensitive branches.
- Use test-friendly abstractions so core logic can be exercised without needing a full runtime environment.

## Why this structure matters
This Copilot instruction file is organized by the key areas that matter most for a fintech project: stack clarity, safe architecture, consistent code quality, strong security hygiene, and reliable testing. The most important rules are the ones that protect sensitive financial logic:
- Explicit architecture conventions keep money flows isolated and easier to review.
- Strong naming, types, and logging improve correctness, observability, and auditability.
- Security rules prevent data leaks and reduce attack surface in a domain where trust is essential.
- Testing expectations ensure that changes do not break critical expense-splitting or transaction behavior.
