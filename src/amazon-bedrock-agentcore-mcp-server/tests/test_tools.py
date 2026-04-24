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

"""Tests for AgentCore management tools."""

from awslabs.amazon_bedrock_agentcore_mcp_server.tools import gateway, memory, runtime
from unittest.mock import patch


_MOCK_GUIDE_RESULT = {
    'guide': '# Mock Guide Content',
    'source': 'bundled',
    'bundled_as_of': '2026-03-30',
    'live_url': 'https://example.com/doc.md',
}


class TestRuntimeTool:
    """Test cases for the runtime management tool."""

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.runtime.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_manage_agentcore_runtime_returns_guide(self, mock_load):
        """Test that manage_agentcore_runtime returns a guide dict."""
        result = runtime.manage_agentcore_runtime()

        assert isinstance(result, dict)
        assert 'guide' in result
        assert isinstance(result['guide'], str)
        assert len(result['guide']) > 0
        assert 'source' in result
        assert 'bundled_as_of' in result
        assert 'live_url' in result
        mock_load.assert_called_once()

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.runtime.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_runtime_calls_load_guide_with_correct_args(self, mock_load):
        """Test that runtime tool passes correct bundled file and URL."""
        runtime.manage_agentcore_runtime()

        args = mock_load.call_args
        assert args[0][0] == 'runtime.md'
        assert 'agentcore-cli' in args[0][1]
        assert 'commands.md' in args[0][1]


class TestMemoryTool:
    """Test cases for the memory management tool."""

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.memory.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_manage_agentcore_memory_returns_guide(self, mock_load):
        """Test that manage_agentcore_memory returns a guide dict."""
        result = memory.manage_agentcore_memory()

        assert isinstance(result, dict)
        assert 'guide' in result
        assert isinstance(result['guide'], str)
        assert len(result['guide']) > 0
        assert 'source' in result
        assert 'bundled_as_of' in result
        assert 'live_url' in result
        mock_load.assert_called_once()

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.memory.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_memory_calls_load_guide_with_correct_args(self, mock_load):
        """Test that memory tool passes correct bundled file and URL."""
        memory.manage_agentcore_memory()

        args = mock_load.call_args
        assert args[0][0] == 'memory.md'
        assert 'agentcore-cli' in args[0][1]
        assert 'memory.md' in args[0][1]


class TestGatewayTool:
    """Test cases for the gateway management tool."""

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.gateway.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_manage_agentcore_gateway_returns_guide(self, mock_load):
        """Test that manage_agentcore_gateway returns a guide dict."""
        result = gateway.manage_agentcore_gateway()
        assert isinstance(result, dict)
        assert 'guide' in result
        assert isinstance(result['guide'], str)
        assert len(result['guide']) > 0
        assert 'source' in result
        assert 'bundled_as_of' in result
        assert 'live_url' in result
        mock_load.assert_called_once()

    @patch(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.gateway.load_guide',
        return_value=_MOCK_GUIDE_RESULT,
    )
    def test_gateway_calls_load_guide_with_correct_args(self, mock_load):
        """Test that gateway tool passes correct bundled file and URL."""
        gateway.manage_agentcore_gateway()

        args = mock_load.call_args
        assert args[0][0] == 'gateway.md'
        assert 'agentcore-cli' in args[0][1]
        assert 'gateway.md' in args[0][1]
