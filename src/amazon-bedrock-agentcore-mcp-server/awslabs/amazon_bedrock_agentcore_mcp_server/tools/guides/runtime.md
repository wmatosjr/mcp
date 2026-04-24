# AgentCore Runtime Deployment Guide

## Prerequisites

- Node.js 20.x or later
- uv for Python agents (https://docs.astral.sh/uv/getting-started/installation/)
- AWS credentials configured

## Installation

```bash
npm install -g @aws/agentcore
```

If upgrading from the old Python CLI (bedrock-agentcore-starter-toolkit), uninstall
it first — both use the `agentcore` command name:

```bash
pip uninstall bedrock-agentcore-starter-toolkit    # if installed via pip
pipx uninstall bedrock-agentcore-starter-toolkit   # if installed via pipx
uv tool uninstall bedrock-agentcore-starter-toolkit # if installed via uv
```

## Quick Start

```bash
agentcore create        # Create a new project (wizard)
cd my-project
agentcore dev           # Test locally
agentcore deploy        # Deploy to AWS
agentcore invoke        # Test deployed agent
```

Or launch the interactive terminal UI: `agentcore`

## Project Structure

```
my-project/
├── agentcore/
│   ├── .env.local          # API keys (gitignored)
│   ├── agentcore.json      # Resource specifications
│   ├── mcp.json            # Gateway and MCP tool config
│   ├── aws-targets.json    # Deployment targets
│   └── cdk/                # CDK infrastructure
├── app/                    # Application code
│   └── <AgentName>/
│       ├── main.py         # Agent entry point
│       ├── pyproject.toml  # Python dependencies
│       └── model/          # Model configuration
```

### Configuration Files

| File                  | Purpose                                                          |
| --------------------- | ---------------------------------------------------------------- |
| `agentcore.json`      | Project, agents, memories, credentials, evaluators, online evals |
| `mcp.json`            | Gateways, gateway targets, and MCP tools                         |
| `aws-targets.json`    | Deployment targets                                               |
| `deployed-state.json` | Runtime state (auto-managed, do not edit)                        |
| `.env.local`          | API keys for local development (gitignored)                      |

## Supported Frameworks

| Framework          | Supported Model Providers          |
| ------------------ | ---------------------------------- |
| Strands Agents     | Bedrock, Anthropic, OpenAI, Gemini |
| LangChain/LangGraph| Bedrock, Anthropic, OpenAI, Gemini |
| GoogleADK          | Gemini only                        |
| OpenAIAgents       | OpenAI only                        |

## Supported Model Providers

| Provider        | API Key Required | Default Model                      |
| --------------- | ---------------- | ---------------------------------- |
| Amazon Bedrock  | No (AWS creds)   | claude-sonnet-4-5-20250929-v1      |
| Anthropic       | Yes              | claude-sonnet-4-5-20250929         |
| Google Gemini   | Yes              | gemini-2.5-flash                   |
| OpenAI          | Yes              | gpt-4o                             |

## Commands Reference

### create — Create a New Project

```bash
# Interactive wizard
agentcore create

# Non-interactive with defaults (Python, Strands, Bedrock, no memory)
agentcore create --name MyProject --defaults

# Custom configuration
agentcore create \
  --name MyProject \
  --framework Strands \
  --model-provider Bedrock \
  --memory shortTerm \
  --output-dir ./projects

# With VPC networking
agentcore create \
  --name MyProject \
  --defaults \
  --network-mode VPC \
  --subnets subnet-abc,subnet-def \
  --security-groups sg-123

# Skip agent creation
agentcore create --name MyProject --no-agent

# Import from Bedrock Agents
agentcore create \
  --name MyImportedAgent \
  --type import \
  --agent-id AGENT123 \
  --agent-alias-id ALIAS456 \
  --region us-east-1 \
  --framework Strands \
  --memory none

# Preview without creating
agentcore create --name MyProject --defaults --dry-run
```

| Flag                      | Description                                                    |
| ------------------------- | -------------------------------------------------------------- |
| `--name <name>`           | Project name (alphanumeric, starts with letter, max 23 chars)  |
| `--defaults`              | Use defaults (Python, Strands, Bedrock, no memory)             |
| `--no-agent`              | Skip agent creation                                            |
| `--type <type>`           | `create` (default) or `import`                                 |
| `--language <lang>`       | `Python` (default)                                             |
| `--framework <fw>`        | `Strands`, `LangChain_LangGraph`, `GoogleADK`, `OpenAIAgents`  |
| `--model-provider <p>`    | `Bedrock`, `Anthropic`, `OpenAI`, `Gemini`                     |
| `--build <type>`          | `CodeZip` (default) or `Container`                             |
| `--api-key <key>`         | API key for non-Bedrock providers                              |
| `--memory <opt>`          | `none`, `shortTerm`, `longAndShortTerm`                        |
| `--protocol <protocol>`   | `HTTP` (default), `MCP`, `A2A`                                 |
| `--network-mode <mode>`   | `PUBLIC` (default) or `VPC`                                    |
| `--subnets <ids>`         | Comma-separated subnet IDs (required for VPC mode)             |
| `--security-groups <ids>` | Comma-separated security group IDs (required for VPC mode)     |
| `--agent-id <id>`         | Bedrock Agent ID (import only)                                 |
| `--agent-alias-id <id>`   | Bedrock Agent Alias ID (import only)                           |
| `--region <region>`       | AWS region for Bedrock Agent (import only)                     |
| `--output-dir <dir>`      | Output directory                                               |
| `--skip-git`              | Skip git initialization                                        |
| `--skip-python-setup`     | Skip venv setup                                                |
| `--dry-run`               | Preview without creating                                       |
| `--json`                  | JSON output                                                    |

### deploy — Deploy Infrastructure to AWS

```bash
agentcore deploy
agentcore deploy -y                  # Auto-confirm
agentcore deploy -y -v               # Auto-confirm with verbose output
agentcore deploy --plan              # Preview without deploying (dry-run)
agentcore deploy --diff              # Show CDK diff without deploying
agentcore deploy --target staging -y # Deploy to a specific target
agentcore deploy -y --json           # JSON output
```

| Flag              | Description                                   |
| ----------------- | --------------------------------------------- |
| `--target <name>` | Deployment target name (default: `"default"`) |
| `-y, --yes`       | Auto-confirm prompts                          |
| `-v, --verbose`   | Resource-level deployment events              |
| `--plan`          | Preview deployment without deploying          |
| `--diff`          | Show CDK diff without deploying               |
| `--json`          | JSON output                                   |

### dev — Local Development Server

```bash
agentcore dev
agentcore dev --agent MyAgent --port 3000
agentcore dev --logs                      # Non-interactive
agentcore dev "Hello" --stream            # Invoke running dev server
agentcore dev "Hello" --agent MyAgent     # Invoke specific agent

# MCP protocol dev commands
agentcore dev list-tools
agentcore dev call-tool --tool myTool --input '{"arg": "value"}'
```

| Flag / Argument      | Description                                          |
| -------------------- | ---------------------------------------------------- |
| `[prompt]`           | Send a prompt to a running dev server                |
| `-p, --port <port>`  | Port (default: 8080; MCP uses 8000, A2A uses 9000)   |
| `-a, --agent <name>` | Agent to run or invoke (required if multiple agents) |
| `-s, --stream`       | Stream response when invoking                        |
| `-l, --logs`         | Non-interactive stdout logging                       |
| `--tool <name>`      | MCP tool name (with `call-tool` prompt)              |
| `--input <json>`     | MCP tool arguments as JSON (with `--tool`)           |

The dev server automatically creates `.venv`, runs `uv sync`, and starts uvicorn
with hot-reload. For non-Bedrock providers, add API keys to
`agentcore/.env.local`.

For container agents, the dev server builds a Docker image and runs it with your
source directory volume-mounted. Changes are picked up by uvicorn's `--reload`
inside the container — no image rebuild needed.

### invoke — Invoke a Deployed Agent

```bash
agentcore invoke "What can you do?"
agentcore invoke --prompt "Hello" --stream
agentcore invoke --agent MyAgent --target staging
agentcore invoke --session-id abc123         # Continue session
agentcore invoke --json                      # JSON output

# MCP protocol invoke
agentcore invoke call-tool --tool myTool --input '{"key": "value"}'
```

| Flag                | Description                                              |
| ------------------- | -------------------------------------------------------- |
| `[prompt]`          | Prompt text (positional argument)                        |
| `--prompt <text>`   | Prompt text (flag, takes precedence over positional)     |
| `--agent <name>`    | Specific agent                                           |
| `--target <name>`   | Deployment target                                        |
| `--session-id <id>` | Continue a specific session                              |
| `--user-id <id>`    | User ID for runtime invocation (default: `default-user`) |
| `--stream`          | Stream response in real-time                             |
| `--tool <name>`     | MCP tool name (use with `call-tool` prompt)              |
| `--input <json>`    | MCP tool arguments as JSON (use with `--tool`)           |
| `--json`            | JSON output                                              |

### status — Check Deployment Status

```bash
agentcore status
agentcore status --agent MyAgent
agentcore status --type evaluator
agentcore status --state deployed
agentcore status --agent-runtime-id abc123
agentcore status --json
```

| Flag                      | Description                                                        |
| ------------------------- | ------------------------------------------------------------------ |
| `--agent-runtime-id <id>` | Look up a specific agent runtime by ID                             |
| `--target <name>`         | Select deployment target                                           |
| `--type <type>`           | Filter: agent, memory, credential, gateway, evaluator, online-eval |
| `--state <state>`         | Filter: deployed, local-only, pending-removal                      |
| `--agent <name>`          | Filter to a specific agent                                         |
| `--json`                  | JSON output                                                        |

### validate — Validate Configuration

```bash
agentcore validate
agentcore validate -d ./my-project
```

| Flag                     | Description       |
| ------------------------ | ----------------- |
| `-d, --directory <path>` | Project directory |

## Resource Management

### add agent — Add an Agent

```bash
# Create new agent from template
agentcore add agent \
  --name MyAgent \
  --framework Strands \
  --model-provider Bedrock \
  --memory shortTerm

# With MCP protocol and VPC networking
agentcore add agent \
  --name MyAgent \
  --framework Strands \
  --model-provider Bedrock \
  --protocol MCP \
  --network-mode VPC \
  --subnets subnet-abc,subnet-def \
  --security-groups sg-123

# Bring your own code
agentcore add agent \
  --name MyAgent \
  --type byo \
  --code-location ./my-agent \
  --entrypoint main.py \
  --language Python

# Import from Bedrock Agents
agentcore add agent \
  --name MyAgent \
  --type import \
  --agent-id AGENT123 \
  --agent-alias-id ALIAS456 \
  --region us-east-1 \
  --framework Strands \
  --memory none
```

| Flag                      | Description                                                |
| ------------------------- | ---------------------------------------------------------- |
| `--name <name>`           | Agent name (alphanumeric + underscores, max 48 chars)      |
| `--type <type>`           | `create` (default), `byo`, or `import`                     |
| `--build <type>`          | `CodeZip` (default) or `Container`                         |
| `--language <lang>`       | `Python` (create); `Python`, `TypeScript`, `Other` (BYO)   |
| `--framework <fw>`        | `Strands`, `LangChain_LangGraph`, `GoogleADK`, `OpenAIAgents` |
| `--model-provider <p>`    | `Bedrock`, `Anthropic`, `OpenAI`, `Gemini`                 |
| `--api-key <key>`         | API key for non-Bedrock providers                          |
| `--memory <opt>`          | `none`, `shortTerm`, `longAndShortTerm`                    |
| `--protocol <protocol>`   | `HTTP` (default), `MCP`, `A2A`                             |
| `--code-location <path>`  | Path to existing code (BYO only)                           |
| `--entrypoint <file>`     | Entry file relative to code-location (BYO)                 |
| `--network-mode <mode>`   | `PUBLIC` (default) or `VPC`                                |
| `--subnets <ids>`         | Comma-separated subnet IDs (VPC mode)                      |
| `--security-groups <ids>` | Comma-separated security group IDs (VPC mode)              |
| `--agent-id <id>`         | Bedrock Agent ID (import only)                             |
| `--agent-alias-id <id>`   | Bedrock Agent Alias ID (import only)                       |
| `--region <region>`       | AWS region for Bedrock Agent (import only)                 |
| `--json`                  | JSON output                                                |

### add identity — Add Credentials

```bash
# API key credential
agentcore add identity --name OpenAI --api-key sk-...

# OAuth credential
agentcore add identity \
  --name MyOAuthProvider \
  --type oauth \
  --discovery-url https://idp.example.com/.well-known/openid-configuration \
  --client-id my-client-id \
  --client-secret my-client-secret \
  --scopes read,write
```

| Flag                       | Description                      |
| -------------------------- | -------------------------------- |
| `--name <name>`            | Credential name                  |
| `--type <type>`            | `api-key` (default) or `oauth`   |
| `--api-key <key>`          | API key value (api-key type)     |
| `--discovery-url <url>`    | OAuth discovery URL (oauth type) |
| `--client-id <id>`         | OAuth client ID (oauth type)     |
| `--client-secret <secret>` | OAuth client secret (oauth type) |
| `--scopes <scopes>`        | OAuth scopes, comma-separated    |
| `--json`                   | JSON output                      |

### remove — Remove Resources

```bash
agentcore remove agent --name MyAgent --force
agentcore remove memory --name SharedMemory
agentcore remove identity --name OpenAI
agentcore remove evaluator --name ResponseQuality
agentcore remove online-eval --name QualityMonitor
agentcore remove gateway --name MyGateway
agentcore remove gateway-target --name WeatherTools
agentcore remove all --force          # Reset everything
agentcore remove all --dry-run        # Preview
```

Run `agentcore deploy` after add or remove to update resources in AWS.

## Observability

### logs — Stream or Search Agent Logs

```bash
agentcore logs                                   # Stream logs (follow mode)
agentcore logs --agent MyAgent
agentcore logs --since 1h --level error
agentcore logs --since 2d --until 1d --query "timeout"
agentcore logs --json
```

| Flag              | Description                                              |
| ----------------- | -------------------------------------------------------- |
| `--agent <name>`  | Select specific agent                                    |
| `--since <time>`  | Start time (e.g. `1h`, `30m`, `2d`, ISO 8601)           |
| `--until <time>`  | End time                                                 |
| `--level <level>` | Filter: error, warn, info, debug                         |
| `-n, --limit <n>` | Maximum number of log lines                              |
| `--query <text>`  | Server-side text filter                                  |
| `--json`          | Output as JSON Lines                                     |

### traces — View Agent Traces

```bash
agentcore traces list
agentcore traces list --agent MyAgent --limit 50
agentcore traces list --since 1h --until now
agentcore traces get <traceId>
agentcore traces get abc123 --agent MyAgent --output ./trace.json
```

## Evaluations

### add evaluator — Custom LLM-as-a-Judge Evaluator

```bash
agentcore add evaluator \
  --name ResponseQuality \
  --level SESSION \
  --model us.anthropic.claude-sonnet-4-5-20250929-v1:0 \
  --instructions "Evaluate the response quality. Context: {context}" \
  --rating-scale 1-5-quality
```

| Flag                      | Description                                                             |
| ------------------------- | ----------------------------------------------------------------------- |
| `--name <name>`           | Evaluator name (alphanumeric + underscore, max 48 chars)                |
| `--level <level>`         | `SESSION`, `TRACE`, or `TOOL_CALL`                                      |
| `--model <model>`         | Bedrock model ID for the LLM judge                                      |
| `--instructions <text>`   | Evaluation prompt with placeholders (e.g. `{context}`)                  |
| `--rating-scale <preset>` | `1-5-quality`, `1-3-simple`, `pass-fail`, `good-neutral-bad`, or custom |
| `--config <path>`         | Config JSON file (overrides model, instructions, rating-scale)          |
| `--json`                  | JSON output                                                             |

### add online-eval — Continuous Agent Monitoring

```bash
agentcore add online-eval \
  --name QualityMonitor \
  --agent MyAgent \
  --evaluator ResponseQuality Builtin.Faithfulness \
  --sampling-rate 10
```

| Flag                         | Description                                   |
| ---------------------------- | --------------------------------------------- |
| `--name <name>`              | Config name                                   |
| `-a, --agent <name>`         | Agent to monitor                              |
| `-e, --evaluator <names...>` | Evaluator name(s), `Builtin.*` IDs, or ARNs   |
| `--evaluator-arn <arns...>`  | Evaluator ARN(s)                              |
| `--sampling-rate <rate>`     | Percentage of requests to evaluate (0.01–100) |
| `--enable-on-create`         | Enable immediately after deploy               |
| `--json`                     | JSON output                                   |

### run eval — On-Demand Evaluation

```bash
# Project mode
agentcore run eval --agent MyAgent --evaluator ResponseQuality --days 7

# Standalone mode (no project required)
agentcore run eval \
  --agent-arn arn:aws:...:runtime/abc123 \
  --evaluator-arn arn:aws:...:evaluator/eval123 \
  --region us-east-1
```

### evals history — View Past Results

```bash
agentcore evals history
agentcore evals history --agent MyAgent --limit 5 --json
```

### pause / resume online-eval

```bash
agentcore pause online-eval QualityMonitor
agentcore resume online-eval QualityMonitor

# Standalone mode (by ARN)
agentcore pause online-eval --arn arn:aws:...:online-eval-config/abc123
agentcore resume online-eval --arn arn:aws:...:online-eval-config/abc123
```

### logs evals — Online Eval Logs

```bash
agentcore logs evals --agent MyAgent --since 1h
agentcore logs evals --follow --json
```

## Utilities

### package — Package Agent Artifacts

```bash
agentcore package
agentcore package --agent MyAgent
agentcore package -d ./my-project
```

### update — Check for CLI Updates

```bash
agentcore update            # Check and install
agentcore update --check    # Check only, don't install
```

## Common Patterns

### CI/CD Pipeline

```bash
agentcore validate
agentcore deploy --plan --json        # Preview changes
agentcore deploy -y --json            # Deploy with auto-confirm
```

### Scripted Project Setup

```bash
agentcore create --name MyProject --defaults
cd MyProject
agentcore add memory --name SharedMemory --strategies SEMANTIC
agentcore deploy -y
```

### JSON Output for Automation

All commands with `--json` output structured data:

```bash
agentcore status --json | jq '.resources[] | select(.resourceType == "agent")'
agentcore invoke "Hello" --json | jq '.response'
```

## Command Aliases

| Command   | Alias |
| --------- | ----- |
| `deploy`  | `dp`  |
| `dev`     | `d`   |
| `invoke`  | `i`   |
| `status`  | `s`   |
| `logs`    | `l`   |
| `traces`  | `t`   |
| `package` | `pkg` |
