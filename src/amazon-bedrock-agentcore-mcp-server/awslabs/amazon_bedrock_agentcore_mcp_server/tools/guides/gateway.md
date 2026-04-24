# AgentCore Gateway Guide

Gateways act as MCP-compatible proxies that route agent requests to backend tools.
They handle authentication, tool discovery, and request routing so your agents can
securely access external MCP servers and APIs.

## Quick Start

Set up your gateway before creating your agent. The agent template will
automatically include the gateway client code.

```bash
# 1. Create a project
agentcore create --name MyProject --defaults
cd MyProject

# 2. Add a gateway
agentcore add gateway --name my-gateway

# 3. Add a target (external MCP server)
agentcore add gateway-target \
  --type mcp-server \
  --name weather-tools \
  --endpoint https://mcp.example.com/mcp \
  --gateway my-gateway

# 4. Create an agent (automatically wired to the gateway)
agentcore add agent --name MyAgent --framework Strands --model-provider Bedrock

# 5. Deploy
agentcore deploy -y
```

The generated agent code includes gateway client setup, authentication, and
environment variable reading out of the box.

## add gateway — Create a Gateway

```bash
# No authorization (development/testing)
agentcore add gateway --name MyGateway

# CUSTOM_JWT authorization (production)
agentcore add gateway \
  --name MyGateway \
  --authorizer-type CUSTOM_JWT \
  --discovery-url https://idp.example.com/.well-known/openid-configuration \
  --allowed-audience my-api \
  --allowed-clients my-client-id \
  --agent-client-id agent-client-id \
  --agent-client-secret agent-client-secret
```

When you provide `--agent-client-id` and `--agent-client-secret`, the CLI
automatically creates a managed OAuth credential that your agent uses to obtain
Bearer tokens at runtime.

| Flag                             | Description                                          |
| -------------------------------- | ---------------------------------------------------- |
| `--name <name>`                  | Gateway name                                         |
| `--description <desc>`           | Gateway description                                  |
| `--authorizer-type <type>`       | `NONE` (default) or `CUSTOM_JWT`                     |
| `--discovery-url <url>`          | OIDC discovery URL (required for CUSTOM_JWT)         |
| `--allowed-audience <values>`    | Comma-separated allowed audiences (CUSTOM_JWT)       |
| `--allowed-clients <values>`     | Comma-separated allowed client IDs (CUSTOM_JWT)      |
| `--allowed-scopes <scopes>`      | Comma-separated allowed scopes (CUSTOM_JWT)          |
| `--agent-client-id <id>`         | Agent OAuth client ID for Bearer token auth          |
| `--agent-client-secret <secret>` | Agent OAuth client secret                            |
| `--no-semantic-search`           | Disable semantic search for tool discovery           |
| `--exception-level <level>`      | Exception verbosity level (default: NONE)            |
| `--json`                         | JSON output                                          |

## Gateway Targets

A gateway target is a backend tool source exposed through a gateway. Five target
types are supported.

### MCP Server (mcp-server)

Connect to an external MCP server endpoint, or deploy a managed MCP server on
Lambda/AgentCoreRuntime (Python/TypeScript).

```bash
agentcore add gateway-target \
  --type mcp-server \
  --name my-tools \
  --endpoint https://mcp.example.com/mcp \
  --gateway my-gateway
```

Supports outbound auth: `oauth`, `api-key`, or `none`.

### API Gateway REST API (api-gateway)

Connect to an existing Amazon API Gateway REST API. The gateway auto-discovers
tools from API routes.

```bash
agentcore add gateway-target \
  --type api-gateway \
  --name PetStore \
  --rest-api-id abc123 \
  --stage prod \
  --tool-filter-path '/pets/*' \
  --tool-filter-methods GET,POST \
  --gateway my-gateway
```

Supports outbound auth: `api-key` or `none`. OAuth is not supported for API
Gateway targets.

### OpenAPI Schema (open-api-schema)

Auto-derive tools from an OpenAPI JSON specification file.

```bash
agentcore add gateway-target \
  --type open-api-schema \
  --name PetStoreAPI \
  --schema specs/petstore.json \
  --gateway my-gateway \
  --outbound-auth oauth \
  --credential-name MyOAuth
```

Outbound auth is required (`oauth` or `api-key`). Schema path is relative to
project root.

### Smithy Model (smithy-model)

Auto-derive tools from a Smithy JSON model file.

```bash
agentcore add gateway-target \
  --type smithy-model \
  --name MyService \
  --schema models/service.json \
  --gateway my-gateway
```

Uses IAM role auth — no outbound auth needed.

### Lambda Function ARN (lambda-function-arn)

Connect to an existing AWS Lambda function by ARN. Tools are defined via a JSON
schema file rather than code scaffolding.

```bash
agentcore add gateway-target \
  --type lambda-function-arn \
  --name MyLambdaTools \
  --lambda-arn arn:aws:lambda:us-east-1:123456789012:function:my-func \
  --tool-schema-file tools.json \
  --gateway my-gateway
```

Uses IAM role auth exclusively — no outbound auth is allowed.

### add gateway-target Flags

| Flag                               | Description                                               |
| ---------------------------------- | --------------------------------------------------------- |
| `--name <name>`                    | Target name                                               |
| `--description <desc>`             | Target description                                        |
| `--type <type>`                    | Target type (required)                                    |
| `--endpoint <url>`                 | MCP server endpoint URL (mcp-server)                      |
| `--language <lang>`                | Implementation language: Python, TypeScript, Other (mcp-server) |
| `--host <host>`                    | Compute host: Lambda or AgentCoreRuntime (mcp-server)     |
| `--gateway <name>`                 | Gateway to attach target to                               |
| `--outbound-auth <type>`           | `oauth`, `api-key`, or `none`                             |
| `--credential-name <name>`         | Existing credential name for outbound auth                |
| `--oauth-client-id <id>`           | OAuth client ID (creates credential inline)               |
| `--oauth-client-secret <secret>`   | OAuth client secret                                       |
| `--oauth-discovery-url <url>`      | OAuth discovery URL                                       |
| `--oauth-scopes <scopes>`          | OAuth scopes, comma-separated                             |
| `--rest-api-id <id>`               | API Gateway REST API ID (api-gateway)                     |
| `--stage <stage>`                  | API Gateway stage name (api-gateway)                      |
| `--tool-filter-path <path>`        | Filter API paths, supports wildcards (api-gateway)        |
| `--tool-filter-methods <methods>`  | Comma-separated HTTP methods (api-gateway)                |
| `--tool-filter-description <desc>` | Tool filter description pattern                           |
| `--schema <path>`                  | Path to schema file (open-api-schema, smithy-model)       |
| `--schema-s3-account <account>`    | AWS account for S3-hosted schema (open-api-schema, smithy-model) |
| `--lambda-arn <arn>`               | Lambda function ARN (lambda-function-arn)                 |
| `--tool-schema-file <path>`        | Tool schema file (lambda-function-arn)                    |
| `--json`                           | JSON output                                               |

> **Note**: `smithy-model` and `lambda-function-arn` use IAM role auth and do not
> support `--outbound-auth`. `open-api-schema` requires `--outbound-auth` (`oauth`
> or `api-key`). `api-gateway` supports `api-key` or `none`. `mcp-server` supports
> `oauth` or `none`.

## Authentication

### Inbound Authentication

Controls how agents authenticate with the gateway.

| Type         | Description                                  | Use Case             |
| ------------ | -------------------------------------------- | -------------------- |
| `NONE`       | No authentication required                   | Development, testing |
| `AWS_IAM`    | SigV4 signed requests                        | AWS-native agents    |
| `CUSTOM_JWT` | OIDC-based JWT validation with Bearer tokens | External IdPs, M2M   |

#### CUSTOM_JWT Setup

```bash
agentcore add gateway \
  --name my-gateway \
  --authorizer-type CUSTOM_JWT \
  --discovery-url https://idp.example.com/.well-known/openid-configuration \
  --allowed-audience my-api \
  --allowed-clients my-client-id \
  --agent-client-id agent-client-id \
  --agent-client-secret agent-client-secret
```

When you provide `--agent-client-id` and `--agent-client-secret`, the CLI
automatically creates a managed OAuth credential that your agent uses to obtain
Bearer tokens at runtime.

### Outbound Authentication

Controls how the gateway authenticates with upstream targets. Configured per target.

| Type      | Description                    | Supported Target Types                        |
| --------- | ------------------------------ | --------------------------------------------- |
| `none`    | No outbound authentication     | mcp-server, api-gateway                       |
| `oauth`   | OAuth2 client credentials flow | mcp-server, open-api-schema                   |
| `api-key` | API key passed to upstream     | api-gateway, open-api-schema                  |
| IAM role  | Automatic IAM role auth        | smithy-model, lambda-function-arn (exclusive)  |

### OAuth Outbound Auth Example

```bash
agentcore add gateway-target \
  --type mcp-server \
  --name secure-tools \
  --endpoint https://api.example.com/mcp \
  --gateway my-gateway \
  --outbound-auth oauth \
  --oauth-client-id my-client \
  --oauth-client-secret my-secret \
  --oauth-discovery-url https://auth.example.com/.well-known/openid-configuration
```

Or reference an existing credential:

```bash
agentcore add identity \
  --name MyOAuthProvider \
  --type oauth \
  --discovery-url https://auth.example.com/.well-known/openid-configuration \
  --client-id my-client \
  --client-secret my-secret

agentcore add gateway-target \
  --type mcp-server \
  --name secure-tools \
  --endpoint https://api.example.com/mcp \
  --gateway my-gateway \
  --outbound-auth oauth \
  --credential-name MyOAuthProvider
```

## Adding a Gateway to an Existing Project

### Recommended: Create a New Agent

The simplest path is to create a new agent after configuring your gateway. The new
agent template will automatically include gateway client code.

```bash
# 1. Add gateway and targets
agentcore add gateway --name my-gateway
agentcore add gateway-target \
  --type mcp-server \
  --name my-tools \
  --endpoint https://mcp.example.com/mcp \
  --gateway my-gateway

# 2. Create a new agent (picks up gateway config automatically)
agentcore add agent --name MyNewAgent --framework Strands --model-provider Bedrock

# 3. Move your custom logic from the old agent to the new one
# 4. Remove the old agent when ready
agentcore remove agent --name MyOldAgent
```

### Manual: Update Existing Agent Code

If you have a heavily customized agent, create a temporary reference agent to get
the correct gateway client code for your setup:

1. Create a temp agent: `agentcore add agent --name TempAgent --framework Strands --model-provider Bedrock`
2. Copy gateway code from `app/TempAgent/mcp_client/client.py` and `app/TempAgent/main.py`
3. Add `mcp-proxy-for-aws` dependency to your agent's `pyproject.toml` (required for AWS_IAM auth)
4. Remove the temp agent: `agentcore remove agent --name TempAgent`

## Local Development

When you have deployed gateways, `agentcore dev` automatically injects gateway
environment variables into your local agent process:

```bash
AGENTCORE_GATEWAY_{NAME}_URL=https://{gateway-id}.gateway.agentcore.{region}.amazonaws.com
AGENTCORE_GATEWAY_{NAME}_AUTH_TYPE=NONE|AWS_IAM|CUSTOM_JWT
```

The gateway name is uppercased with hyphens replaced by underscores. Gateway env
vars require a prior deployment — run `agentcore deploy` before `agentcore dev`.

## Removing Gateways

```bash
agentcore remove gateway-target --name WeatherTools
agentcore remove gateway --name MyGateway
```

Then redeploy: `agentcore deploy`

## Key Points

- Set up gateways before creating agents for automatic wiring
- Gateway config lives in `mcp.json` (separate from `agentcore.json`)
- Five target types: mcp-server, api-gateway, open-api-schema, smithy-model,
  lambda-function-arn
- Inbound auth: NONE, AWS_IAM, CUSTOM_JWT
- Outbound auth varies by target type
- `agentcore dev` auto-injects gateway env vars after first deploy
