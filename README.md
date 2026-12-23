# Awesome Enterprise MCP

A list of products, projects and specifications for running the Model Context Protocol (MCP) in organizations.

> **Disclosure:** maintained by a team whose clients include some of the companies named here. Entries are alphabetical within each section, and any project that meets the rules in [contributing.md](contributing.md) can add itself. Corrections are welcome as issues.

## Contents

[Guides and comparisons](#guides-and-comparisons) · [Enterprise MCP gateways](#enterprise-mcp-gateways) · [Agent identity and access](#agent-identity-and-access) · [Managed MCP hosting](#managed-mcp-hosting) · [MCP security scanners](#mcp-security-scanners) · [Registries](#registries) · [Specifications and standards](#specifications-and-standards) · [Contributing](#contributing) · [License](#license)

## Guides and comparisons

- [Awesome Free MCP Hosting](https://github.com/mcp-gateways/awesome-free-mcp-hosting) - Lists free plans and free trials for hosting remote MCP servers, with each provider's free limits linked to its own pricing or docs page.
- [Best Enterprise Agent Gateways](https://github.com/mcp-gateways/best-enterprise-agent-gateways) - Compares agent gateways and agent identity providers on per-agent identity, OAuth or OIDC sign-in, per-agent access, delegated credentials and per-agent audit logs.
- [Best Enterprise MCP Gateways](https://github.com/mcp-gateways/best-enterprise-mcp-gateways) - Compares commercial and open source MCP gateways on caller sign-in, access per role or tool, upstream credentials held by the gateway and audit export.
- [Best Managed MCP Platforms](https://github.com/mcp-gateways/best-managed-mcp-platforms) - Compares platforms that run MCP servers for you, by client authentication, secrets, scaling and per-server logs.
- [How MCP authorization works](https://github.com/mcp-gateways/mcp-authorization) - Guide to the MCP authorization flow step by step, from protected resource metadata and client registration to PKCE, resource indicators, token audience and step-up.
- [How to host a remote MCP server](https://github.com/mcp-gateways/mcp-server-hosting) - Guide to running an MCP server over Streamable HTTP, covering endpoint rules, stateless scaling, authorization, upstream secrets, streaming and logs.
- [MCP audit logging: what to record for each tool call](https://github.com/mcp-gateways/mcp-audit-logging) - Guide to the fields an MCP audit record needs, where the protocol and the access token expose each one, what never to log, and how records reach a SIEM.
- [MCP security: risks and controls](https://github.com/mcp-gateways/mcp-security) - Guide that pairs each MCP security risk, from token passthrough and SSRF to tool poisoning and prompt injection, with the control its source gives.
- [What is agent identity?](https://github.com/mcp-gateways/agent-identity) - Guide to giving AI agents their own identities and credentials, acting as themselves or for a user through token exchange, with access and audit per agent.
- [What is an MCP gateway?](https://github.com/mcp-gateways/mcp-gateway) - Guide to what an MCP gateway does, what it enforces, how it differs from an MCP proxy or server, and how to evaluate one.

## Enterprise MCP gateways

- [Aembit MCP Identity Gateway](https://docs.aembit.io/user-guide/deploy-install/mcp-identity-gateway/) - Gateway in Aembit's access platform, which treats AI agents as attested workload identities; users sign in through an OIDC provider, blocked tools are refused, and it holds per-user OAuth tokens.
- [Agen.co](https://developers.frontegg.com/agen-for-work/sources/custom-connectors) - Frontegg's governance proxy for agent tool access; custom connectors put your MCP servers and APIs behind its MCP gateway, tools stay denied until a policy grants them, and each call is logged.
- [agentgateway](https://agentgateway.dev/docs/standalone/latest/documentation/mcp/mcp-authz/) - Open source proxy for MCP, A2A and LLM traffic, created by Solo.io; CEL rules on token claims decide the tools each client reaches, and on Solo Enterprise an agent service account is the token actor.
- [Amazon Bedrock AgentCore Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway.html) - Managed AWS gateway giving agents one entry point to tools; callers present a JWT or IAM credentials, Cedar policies check calls per agent principal, and it stores upstream OAuth clients and API keys.
- [Arcade](https://docs.arcade.dev/en/operate/governance/mcp-gateways) - Platform whose MCP gateways combine tools from several servers; users sign in through an OIDC provider, groups limit tools, each agent can get its own tool executor API key, and it hosts MCP servers.
- [Azure API Management](https://learn.microsoft.com/en-us/azure/api-management/mcp-server-overview) - Azure's API gateway, which fronts MCP servers or exposes REST APIs as MCP tools; clients present Entra ID tokens and a credential manager adds upstream OAuth tokens.
- [Bifrost](https://docs.getbifrost.ai/features/governance/mcp-tools) - Open source AI gateway that also acts as an MCP gateway; virtual keys carry an allow-list of MCP clients and tools, and it stores OAuth tokens per identity.
- [Boomi MCP Gateway](https://help.boomi.com/docs/Atomsphere/AIGateway/MCPGateway/mcpx_overview) - Self-hosted MCP gateway in Boomi AI Gateway, formerly Lunar.dev MCPX; users sign in through your IdP, access profiles set servers and tools per role or agent, and secrets are injected at runtime.
- [Choreo AI Gateway](https://choreolabs.com/api-platform/docs/ai-gateway/2026.10.0/mcp-governance/) - Choreo Labs' gateway for LLM APIs, MCP servers and A2A agents, with an Apache-2.0 open source core; it validates access tokens, limits tools by claims or scopes and attaches upstream credentials.
- [Cloudflare MCP server portals](https://developers.cloudflare.com/cloudflare-one/access-controls/ai-controls/mcp-portals/) - Cloudflare Access feature that puts several MCP servers behind one endpoint; people sign in with your IdP, each agent can get its own Access service token, and admins can turn off single tools.
- [Composio](https://composio.dev/mcp-gateway) - Platform of hosted app toolkits that also sits in front of your remote MCP servers; session policies filter tools on each call and credentials are injected server-side.
- [Docker MCP Gateway](https://github.com/docker/mcp-gateway) - Open source gateway behind Docker Desktop's MCP Toolkit that runs catalog MCP servers in isolated containers behind one endpoint, keeps their secrets and runs OAuth flows for upstream services.
- [Enkrypt AI MCP Gateway](https://docs.enkryptai.com/api-introductions/mcp-gateways-api-reference/introduction) - Gateway between agents and MCP servers, with an Apache-2.0 open source core; it combines registered servers into gateways and applies input and output guardrails per server to tool calls.
- [IBM ContextForge](https://ibm.github.io/mcp-context-forge/architecture/security-features/) - Open source registry and proxy that federates MCP, A2A and REST or gRPC APIs, with OIDC single sign-on, RBAC per team and tool, and encrypted upstream tokens.
- [Kong AI Gateway](https://developer.konghq.com/ai-gateway/mcp/) - Kong's API gateway with MCP proxying and REST-to-MCP mapping; ACLs limit tools by consumer, agents can be principals in Kong Identity, and logs go out over OpenTelemetry.
- [LangSmith Tool Gateway](https://docs.langchain.com/langsmith/tool-gateway) - Layer in LangSmith, in beta, between agents and MCP servers; agents call with API keys bound to an agent environment, and it picks stored credentials per user or agent and applies per-tool policies.
- [Lasso MCP Gateway](https://github.com/lasso-security/mcp-gateway) - Open source proxy from Lasso Security that starts the MCP servers listed in an mcp.json file, masks tokens and other sensitive data in traffic, and checks server reputation before loading.
- [LiteLLM](https://docs.litellm.ai/docs/mcp_control) - Open source AI gateway with one MCP endpoint; MCP servers and tools are granted per key, team, organization or user, and each registered agent can get its own virtual key.
- [MartLLM](https://martllm.com/docs/mcp) - Hosted MCP endpoint over 340+ media and text models from third-party sellers, with a quote before each call: max_cost refuses a call above the ceiling, and media links expire.
- [MCP Gateway & Registry](https://github.com/agentic-community/mcp-gateway-registry) - Open source gateway and registry for MCP servers, A2A agents and skills; an nginx gateway checks auth and routes calls, and the registry keeps the inventory, access model and audit trail.
- [MCP Manager](https://docs.mcpmanager.ai/mcp-gateway-concepts/architecture-and-trust) - Hosted MCP gateway from Usercentrics; admins choose the tools each gateway exposes, headless agents get their own tokens, and credentials sit in an encrypted vault.
- [Merge Agent Handler](https://docs.merge.dev/merge-agent-handler/how-it-works) - Merge-hosted MCP endpoint in front of Merge's connectors and your remote MCP servers; employees sign in through SSO, IdP groups map to tools, and it stores each user's credentials.
- [Microsoft MCP Gateway](https://github.com/microsoft/mcp-gateway) - Open source reverse proxy and control plane that deploys MCP servers to Kubernetes and routes each request; Entra ID app roles decide which users or service principals reach servers and tools.
- [Mintive](https://www.mintive.com/mcp-gateway) - Managed MCP gateway, formerly MintMCP, that signs users in through SSO, scopes tools per role or agent identity, holds upstream credentials, hosts MCP servers and exports logs to a SIEM.
- [MuleSoft Agent Fabric](https://docs.mulesoft.com/gateway/latest/agent-secure) - MuleSoft's control plane for agents, where each agent has its own non-human IdP account; Omni Gateway checks callers with OAuth 2.0, OIDC or JWT, limits tools by claims and brokers per-user tokens.
- [NeuralTrust TrustGate](https://docs.neuraltrust.ai/trustgate/mcp/overview) - Gateway for LLM, MCP and A2A traffic, with an Apache-2.0 open source core; its MCP plane is an OAuth 2 server, each deployed agent gets an application key, and it vaults upstream credentials.
- [Obot](https://docs.obot.ai/architecture/request-flows/) - Open source MCP gateway with a server catalog; profiles grant tools to users and groups, upstream OAuth tokens stay with Obot, and the hosted Obot Cloud also runs MCP servers.
- [Peta](https://docs.peta.io/) - Self-hosted MCP gateway, vault and policy engine under the Elastic License 2.0; it issues each agent its own access token, applies per-user, per-agent and per-tool rules and injects credentials.
- [Prisma AIRS AI Gateway](https://portkey.ai/docs/product/mcp-gateway) - Palo Alto Networks' AI gateway, formerly Portkey, whose MCP gateway signs users in with OAuth 2.1 or your IdP, controls which users reach each server, injects upstream credentials and logs requests.
- [Runlayer](https://docs.runlayer.com/connecting-clients) - Hosted or self-hosted MCP gateway and catalog; people sign in through OAuth or SSO, access rules grant servers or tools to users, groups, roles or agent accounts, and audit logs export to S3.
- [Speakeasy MCP Gateway](https://www.speakeasy.com/docs/ai-control-plane/mcp-gateway) - MCP gateway in Speakeasy's AI Control Plane, under AGPL-3.0; it is each endpoint's OAuth server, gives agents their own principal (beta), narrows tools per role, person or agent, and hosts servers.
- [StackOne](https://docs.stackone.com/ai-platforms/mcp-server) - Connector platform that hosts an MCP server for its catalog of 770+ connectors and turns remote MCP servers into governed connectors; people pick actions per system, and credentials stay in StackOne.
- [ToolHive](https://github.com/stacklok/toolhive) - Open source MCP platform from Stacklok that runs each server in an isolated container, with a gateway, registry and Kubernetes operator; it can enforce identity and access policy per request.
- [Traefik Hub MCP Gateway](https://doc.traefik.io/traefik-hub/mcp-gateway/mcp) - MCP add-on for the self-hosted Traefik Hub API Gateway; agents are OAuth clients in your IdP, and it validates OAuth 2.1 JWTs and allows or denies tools and their arguments by token claims.
- [TrueFoundry](https://www.truefoundry.com/docs/ai-gateway/mcp/mcp-gateway-auth-security) - AI gateway with an MCP gateway; each registered agent has its own identity, admins set the tools each user, team or agent can call, and it injects stored OAuth tokens and exports OpenTelemetry traces.
- [Tyk](https://tyk.io/docs/ai-management/mcp-gateway/overview) - Open source API gateway that proxies remote MCP servers; each agent gets a key bound to a policy that lists the tools it may call, and OpenTelemetry spans carry MCP attributes.
- [Willow](https://withwillow.ai/platform/mcp-gateway) - MCP gateway, formerly Webrix, that signs users in through SSO, grants tools by group, gives background agents their own keys and can run per-user upstream OAuth.
- [Workato Enterprise MCP](https://docs.workato.com/en/mcp/mcp-gateway.html) - Workato-hosted MCP servers built from recipes, API collections or templates, behind an MCP gateway that also proxies third-party servers, with SSO sign-in, tool-level RBAC and SIEM log streaming.
- [WSO2 API Manager](https://github.com/wso2/product-apim) - Open source API manager, sold as Choreo API Manager, that can wrap an external MCP server; OAuth scopes on single tools map to user roles.
- [Zuplo](https://zuplo.com/docs/mcp-gateway/overview) - MCP gateway in Zuplo's API management platform; users sign in through your OIDC IdP, the gateway acts as the OAuth 2.1 server and brokers upstream credentials, and policies filter tools per route.

## Agent identity and access

Many gateways in the section above also give each agent an identity of its own; [Best Enterprise Agent Gateways](https://github.com/mcp-gateways/best-enterprise-agent-gateways) compares them with the products below.

- [Amazon Bedrock AgentCore Identity](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/identity.html) - AWS service that registers each agent as a workload identity in an agent directory and keeps OAuth tokens per agent and user in a token vault.
- [Auth0 AI Identity for B2B](https://auth0.com/ai/docs/intro/user-authentication) - Auth0's identity for AI agents: agents use client credentials, resource-scoped tokens limit the MCP servers and APIs they reach, and Token Vault holds third-party tokens.
- [Clerk](https://clerk.com/docs/guides/ai/agent-management) - Authentication platform whose agent features let agents act as your users through OAuth sign-in and consent, and give each agent a Clerk machine that mints M2M tokens.
- [Descope](https://docs.descope.com/agentic-identity-hub) - Agentic Identity Hub that gives each agent a stable Agent ID, decides which scopes it may request per resource and holds third-party tokens in Connections.
- [Gravitee Agent Management](https://documentation.gravitee.io/gravitee-gamma/agent-management/import/create-an-agent-identity) - Part of Gravitee Gamma; registers each agent as an OAuth client in Gravitee Access Management, and MCP tool policies can name agents as principals.
- [Keycard](https://docs.keycard.ai/use-cases/agent-with-its-own-identity/) - Registers each agent as an application with its own credentials, checks each access request against Cedar policy and issues short-lived credentials per call.
- [Microsoft Entra Agent ID](https://learn.microsoft.com/en-us/entra/agent-id/agent-identities) - Gives AI agents Microsoft Entra identities, created from blueprints, that sign in with OAuth and get permission grants; Conditional Access for agents needs Microsoft Agent 365 or Microsoft 365 E7.
- [Okta for AI Agents](https://help.okta.com/oie/en-us/content/topics/ai-agents/ai-agent-secure.htm) - Registers AI agents in Okta's directory, gives each one resource connections with allowed scopes, and streams agent System Log events to EventBridge or Splunk Cloud.
- [Stytch](https://stytch.com/docs/connected-apps/overview) - Connected Apps makes your Stytch-powered app an OAuth and OIDC authorization server; each AI agent registers as a client, acts within scopes a user consents to, and organizations can allowlist apps.
- [WorkOS](https://workos.com/docs/authkit/agent-registration) - Agent Registration in WorkOS AuthKit gives AI agents their own credentials for your service; tokens name the agent and, once a user claims it, that user, and scopes follow trust levels.

## Managed MCP hosting

Several gateways in the first section also run MCP servers for you; [Best Managed MCP Platforms](https://github.com/mcp-gateways/best-managed-mcp-platforms) compares them with the platforms below.

- [Airbyte MCP](https://docs.airbyte.com/platform/airbyte-mcp) - Airbyte-hosted MCP server at mcp.airbyte.com; agents sign in to Airbyte Cloud over OAuth or as an Airbyte application, build and fix pipelines and, on paid plans, read data from connected sources.
- [Alpic](https://docs.alpic.ai/build-deploy/endpoints) - Serverless platform for MCP servers and MCP Apps; each deployment gets an alpic.live domain serving Streamable HTTP and SSE, and the server's own code authenticates clients.
- [Amazon Bedrock AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-mcp.html) - AWS serverless runtime that deploys MCP servers from code or a container image, runs each session in its own microVM and accepts IAM SigV4 or OAuth JWT.
- [Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-mcp-tutorial) - Azure's serverless functions service with a guide to hosting remote MCP servers; clients use access keys or Entra ID OAuth, which is in preview.
- [Boomi Connect](https://help.boomi.com/docs/Atomsphere/AIGateway/MCPGateway/routing/BoomiConnect/Connect_overview) - Managed MCP connector service; each configuration gets its own MCP server URL, users sign in through your IdP, and Boomi stores their tokens for the upstream app.
- [Cloudflare Workers](https://developers.cloudflare.com/agents/guides/remote-mcp-server/) - Serverless platform where an MCP server built with the Agents SDK deploys as a Worker, serves Streamable HTTP and signs clients in through Cloudflare Access or OAuth.
- [Google Cloud Run](https://docs.cloud.google.com/run/docs/host-mcp-servers) - Serverless container platform that hosts MCP servers over Streamable HTTP; requests need the Cloud Run Invoker IAM role, and servers read secrets from Secret Manager.
- [Nango](https://nango.dev/docs/guides/agent-sessions) - Integration platform whose agent sessions give an agent one Nango-hosted MCP URL and a scoped, expiring token to call tools across connected APIs without seeing the provider credentials.
- [Tray.ai Agent Gateway](https://tray.ai/documentation/platform/artificial-intelligence/agent-gateway/connecting-clients) - Publishes Tray workflows and connector operations as tools on MCP servers hosted by Tray; clients sign in with a Tray account over OAuth2 or use a token.
- [Vercel](https://vercel.com/docs/mcp/deploy-mcp-servers-to-vercel) - Hosts MCP servers built with the mcp-handler package on Vercel Functions, serving Streamable HTTP at /api/mcp; the package checks bearer tokens from an authorization server you provide.
- [Zapier MCP](https://docs.zapier.com/mcp/overview/how-servers-work) - Zapier-hosted MCP server for actions across Zapier's app catalog; clients sign in with OAuth or a connection token, and each server keeps a history of tool calls.

## MCP security scanners

- [AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) - Open source AI red-teaming platform from Tencent Zhuque Lab; its MCP scan checks an MCP server's source directory or a running server.
- [Cisco MCP Scanner](https://github.com/cisco-ai-defense/mcp-scanner) - Open source scanner from Cisco AI Defense that checks an MCP server's tools, prompts, resources and source code with YARA rules, LLM analysis or the AI Defense API.
- [Enkrypt AI MCP Hub](https://docs.enkryptai.com/api-introductions/mcp-hub-api-reference/introduction) - Scanning API that checks MCP servers from GitHub repos, npm packages or live endpoints for prompt injection, data exfiltration and shadow tools.
- [MCP Watch](https://github.com/kapilduraphe/mcp-watch) - Open source CLI that scans MCP server code in a GitHub repo or local folder for hardcoded credentials, tool poisoning, prompt injection and command injection.
- [Nova Proximity](https://github.com/Nova-Hunting/nova-proximity) - Open source scanner that lists an MCP server's tools, prompts and resources and checks them against NOVA rules for prompt injection and jailbreak patterns.
- [Promptfoo](https://www.promptfoo.dev/docs/red-team/mcp-security-testing/) - Open source LLM testing and red-teaming tool; its MCP tests cover tool poisoning, data exfiltration and prompt injection, against a server directly or through a client.
- [Snyk Agent Scan](https://github.com/snyk/agent-scan) - Open source CLI that finds the MCP servers and other agent components installed on a machine and scans them for prompt injection and hidden malicious payloads.

## Registries

- [AWS Agent Registry](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/registry.html) - Managed AWS catalog where teams publish MCP servers, agents and skills through an approval workflow, and agents search it through an MCP endpoint.
- [Azure API Center](https://learn.microsoft.com/en-us/azure/api-center/register-discover-mcp-server) - Azure's API inventory, which registers remote and local MCP servers, lists them in a portal and serves an MCP registry endpoint for VS Code and GitHub Copilot.
- [Choreo API Portal & AI Hub](https://choreolabs.com/api-platform/docs/api-portal/next/overview/) - Choreo Labs' developer portal, documented as API Portal & MCP Hub, that catalogs APIs and MCP servers, implements the MCP registry specification and issues credentials a separate gateway enforces.
- [Docker MCP Catalog](https://docs.docker.com/ai/mcp-catalog-and-toolkit/catalog/) - MCP servers packaged as Docker images on Docker Hub, in beta; custom catalogs let an organization limit servers to an approved set and add private ones.
- [GitHub MCP Registry](https://docs.github.com/en/copilot/concepts/customizations/mcp) - Curated list of MCP servers from partners and the community, in public preview.
- [Glama](https://glama.ai/mcp/servers) - Public registry of MCP servers with filters by language, hosting and category, and a REST API for querying the directory.
- [Google Cloud Agent Registry](https://docs.cloud.google.com/agent-registry/register-mcp-servers) - Catalog that registers Google's remote MCP servers and labeled Cloud Run or GKE services automatically, and external MCP servers by hand.
- [Kong MCP Registry](https://developer.konghq.com/catalog/mcp-registry/) - Registry in Kong Konnect's Catalog, in tech preview, built on the MCP Registry API; only clients with Konnect access tokens can query it.
- [MCP Registry](https://github.com/modelcontextprotocol/registry) - Registry service from the MCP project that gives MCP clients a list of published MCP servers through a public API.
- [PulseMCP](https://www.pulsemcp.com/api) - Directory of MCP servers built from submissions, crawling and the official MCP Registry; its sub-registry API follows the generic MCP Registry API and adds popularity and security data.
- [Smithery](https://www.smithery.ai/) - Public directory of MCP servers, now part of Arcade; since October 31, 2026 it lists servers without proxying or hosting them.

## Specifications and standards

- [Identity Assertion JWT Authorization Grant](https://datatracker.ietf.org/doc/draft-ietf-oauth-identity-assertion-authz-grant/) - IETF draft, informally Cross-App Access, in which an app uses an SSO identity assertion to get a token for another app's API; MCP Enterprise-Managed Authorization applies it.
- [MCP Authorization Extensions](https://github.com/modelcontextprotocol/ext-auth) - Optional authorization extensions to MCP, with Enterprise-Managed Authorization and OAuth Client Credentials marked stable.
- [Model Context Protocol specification](https://modelcontextprotocol.io/specification/2026-07-28) - The protocol specification, version 2026-07-28, including its transports and the OAuth-based authorization for HTTP transports.
- [OAuth 2.0 Authorization Server Issuer Identification (RFC 9207)](https://datatracker.ietf.org/doc/html/rfc9207) - Adds an iss parameter to authorization responses against mix-up attacks; MCP authorization servers should send it, and MCP clients must check it against the expected issuer.
- [OAuth 2.0 Authorization Server Metadata (RFC 8414)](https://datatracker.ietf.org/doc/html/rfc8414) - Metadata that tells a client an authorization server's endpoints and capabilities; MCP authorization servers provide it or OpenID Connect Discovery.
- [OAuth 2.0 Dynamic Client Registration (RFC 7591)](https://datatracker.ietf.org/doc/html/rfc7591) - Lets a client register itself with an authorization server; MCP deprecates it and keeps it for authorization servers that do not support Client ID Metadata Documents.
- [OAuth 2.0 Protected Resource Metadata (RFC 9728)](https://datatracker.ietf.org/doc/html/rfc9728) - Metadata format for an OAuth protected resource; an MCP server that uses MCP authorization must publish it so clients can find its authorization server.
- [OAuth 2.0 Token Exchange (RFC 8693)](https://datatracker.ietf.org/doc/html/rfc8693) - Defines how to request tokens from an OAuth authorization server, including for impersonation and delegation; MCP Enterprise-Managed Authorization uses it.
- [OAuth 2.1 Authorization Framework](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/) - IETF draft that replaces OAuth 2.0 (RFC 6749) and Bearer Token Usage (RFC 6750); MCP authorization servers must implement it.
- [OAuth Client ID Metadata Document](https://datatracker.ietf.org/doc/draft-ietf-oauth-client-id-metadata-document/) - IETF draft in which a client uses an HTTPS URL as its client ID; MCP clients and authorization servers should support it.
- [OpenID Connect Discovery 1.0](https://openid.net/specs/openid-connect-discovery-1_0.html) - Lets a client find an OpenID provider's endpoints and capabilities; MCP authorization servers provide it or RFC 8414 metadata, and MCP clients must support both.
- [OpenTelemetry semantic conventions for MCP](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/mcp.md) - Span and metric names and attributes for MCP clients and servers, in the OpenTelemetry GenAI conventions repository, in development status.
- [Resource Indicators for OAuth 2.0 (RFC 8707)](https://www.rfc-editor.org/rfc/rfc8707.html) - Lets a client name the resource a token is for; MCP clients must send the resource parameter, and MCP servers must check that a token was issued for them.

## Contributing

To add a project, open a pull request that edits this README. Read [contributing.md](contributing.md) first: it gives the entry rules, the entry format and the checks each pull request runs. The comparison lists above are separate and take suggestions as issues in their own repos.

## License

This list is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See [LICENSE](LICENSE).
