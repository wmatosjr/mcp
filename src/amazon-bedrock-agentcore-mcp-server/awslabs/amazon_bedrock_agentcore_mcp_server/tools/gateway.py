# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""AgentCore Gateway Tool — MCP Gateway lifecycle and operations guidance.

Comprehensive gateway operations including creation, target management,
authentication configuration, and local development integration.
"""

from ..utils.guide_loader import load_guide
from typing import Any, Dict


# Source URL for the latest CLI gateway documentation
_LIVE_URL = 'https://raw.githubusercontent.com/aws/agentcore-cli/main/docs/gateway.md'
_BUNDLED_FILE = 'gateway.md'
_BUNDLED_AS_OF = '2026-04-06'


def manage_agentcore_gateway() -> Dict[str, Any]:
    """Provides comprehensive information on deploying MCP Gateways.

    This tool returns detailed documentation about:
    - Gateway creation with agentcore add gateway
    - Gateway target types (mcp-server, api-gateway, open-api-schema,
      smithy-model, lambda-function-arn)
    - Inbound authentication (NONE, AWS_IAM, CUSTOM_JWT)
    - Outbound authentication (oauth, api-key, none)
    - Identity/credential management
    - Gateway configuration in mcp.json
    - Local development with gateway environment variables

    Use this tool to understand the complete process of deploying and
    managing MCP Gateways in AgentCore.
    """
    return load_guide(_BUNDLED_FILE, _LIVE_URL, _BUNDLED_AS_OF)
