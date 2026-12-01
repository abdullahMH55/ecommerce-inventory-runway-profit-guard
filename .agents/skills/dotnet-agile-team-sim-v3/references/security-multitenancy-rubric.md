# ASP.NET Core Security and Multi-Tenancy Review Rubric

Use this checklist alongside `references/dotnet-pr-rubric.md` whenever `[Tech Lead]` reviews authentication, authorization, public APIs, webhook endpoints, rate limiting, or multi-tenant data access. Tag every finding with `[BLOCKER]`, `[MAJOR]`, or `[NIT]`.

## 1. OWASP API Security Top 10 (.NET Backend Focus)

- **API1 - Broken Object Level Authorization (BOLA / IDOR) (`[BLOCKER]`):** Every endpoint accepting an entity ID (e.g., `GET /orders/{id}`, `DELETE /invoices/{id}`) must verify ownership or tenant scope before returning or mutating data. Reject queries that fetch solely by primary key without verifying tenant or user ownership.
- **API2 - Broken Authentication (`[BLOCKER]`):** Flag weak secrets, missing expiration checks, tokens stored/logged in plain text, or missing brute-force/lockout protections on login and token-refresh endpoints.
- **API3 - Broken Object Property Level Authorization (BOPLA / Mass Assignment) (`[BLOCKER]`):** Reject binding EF Core domain entities directly as controller/endpoint input DTOs. Require explicit request DTOs so callers cannot overwrite sensitive fields (such as `Role`, `TenantId`, `IsApproved`, or `Balance`) and explicit response DTOs so internal fields/hashes never leak.
- **API4 - Unrestricted Resource Consumption (`[MAJOR]` / `[BLOCKER]`):** Require hard pagination caps (`MaxPageSize`), request body size limits on uploads/webhooks, and timeouts on outbound HTTP/DB calls.
- **API5 - Broken Function Level Authorization (BFLA) (`[BLOCKER]`):** Verify admin or privileged operations enforce explicit authorization policies rather than relying solely on hiding routes or checking authentication without role/permission verification.
- **API7 - Server-Side Request Forgery (SSRF) (`[BLOCKER]`):** If the API fetches user-supplied URLs (for example, outbound webhooks or image imports), require strict URL allowlisting/scheme validation and blocking private/loopback IP ranges.
- **API8 - Security Misconfiguration (`[MAJOR]`):** Flag wildcard CORS with credentials (`AllowAnyOrigin` + `AllowCredentials`), exposed Swagger/developer exception pages in production, or sensitive headers/tokens written to structured logs.
- **API10 - Unsafe Consumption of External APIs (`[MAJOR]`):** Treat third-party webhook payloads and upstream API responses as untrusted input. Verify HMAC signatures using constant-time comparison (`CryptographicOperations.FixedTimeEquals`), enforce schema validation, and apply Polly timeouts/circuit breakers.

## 2. JWT, RBAC, and ASP.NET Core Authorization

- **Strict `TokenValidationParameters` (`[BLOCKER]`):** Verify `ValidateIssuer`, `ValidateAudience`, `ValidateLifetime`, and `ValidateIssuerSigningKey` are all enabled with minimal `ClockSkew`, and that signing keys come from secure configuration/secret stores (never hardcoded in `appsettings.json` or source code).
- **Short-Lived Access Tokens & Refresh Rotation (`[MAJOR]`):** Flag long-lived access tokens without revocation strategy; expect hashed refresh tokens in storage with rotation and reuse detection when refresh flows exist.
- **Policy-Based Authorization (`[MAJOR]`):** Prefer named policies and custom `IAuthorizationHandler` requirements over scattered hardcoded `User.IsInRole(...)` checks across business logic.
- **Fail-Closed Defaults (`[BLOCKER]`):** Confirm endpoints are protected by default (e.g., fallback policy or controller-level `[Authorize]`) and only explicitly opt out with `[AllowAnonymous]` where intended.

## 3. Multi-Tenancy and Tenant Isolation (EF Core & Infrastructure)

- **Trusted Tenant Resolution (`[BLOCKER]`):** Resolve `TenantId` from authenticated JWT claims or a verified server-side API key lookup via a scoped `ITenantProvider`. Reject trusting a raw client-supplied `X-Tenant-Id` header or route parameter without verifying the caller belongs to that tenant.
- **EF Core Global Query Filters (`[BLOCKER]`):** Require `HasQueryFilter(e => e.TenantId == _tenantProvider.TenantId)` on all tenant-owned entities. Verify the filter references a DbContext instance property (not a captured closure variable that freezes the first tenant's ID in EF Core's compiled model cache).
- **Auditing `IgnoreQueryFilters()` (`[BLOCKER]`):** Any call to `.IgnoreQueryFilters()` must have an explicit justification (such as a system-level background job) and manual tenant filtering; reject casual usage.
- **Automatic Tenant Stamping (`[MAJOR]`):** Ensure `TenantId` is enforced on inserts/updates (via a SaveChanges interceptor or domain constructor) and cannot be mutated to another tenant's ID.
- **Composite Indexing & Uniqueness (`[MAJOR]`):** Ensure unique constraints (like SKU, OrderNumber, or Email per tenant) are composite indexes including `TenantId` so one tenant cannot block or collide with another.
- **Cross-Tenant Leakage Outside SQL (`[BLOCKER]`):**
  - **Caching (Redis / MemoryCache):** Every cache key for tenant data must be prefixed with `tenant:{tenantId}:...`.
  - **Background Jobs (Hangfire / `BackgroundService`):** Because background workers have no `HttpContext`, verify each job explicitly receives and scopes execution by `TenantId`.

## 4. Rate Limiting and Abuse Protection

- **ASP.NET Core Rate Limiting Middleware (`[MAJOR]`):** Verify high-risk endpoints (authentication, webhooks, heavy reporting, public APIs) use `.NET` `AddRateLimiter` with an appropriate algorithm (Sliding Window or Token Bucket for APIs, Concurrency limiter for expensive operations).
- **Partitioning Strategy (`[MAJOR]`):** Partition rate limits per `TenantId`, API key, or authenticated user ID (falling back to client IP only for anonymous endpoints) so one noisy tenant cannot exhaust quotas for others.
- **Standards-Compliant Rejections (`[NIT]` / `[MAJOR]`):** Return `429 Too Many Requests` with a `Retry-After` header and structured `ProblemDetails` payload.
