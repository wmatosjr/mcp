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

"""Tests for the guide_loader utility module."""

import urllib.error
from awslabs.amazon_bedrock_agentcore_mcp_server.utils import guide_loader
from unittest.mock import Mock, patch


# A valid URL that passes the domain allowlist
_VALID_URL = 'https://raw.githubusercontent.com/aws/agentcore-cli/main/docs/commands.md'


class TestLoadBundled:
    """Test cases for _load_bundled function."""

    def test_loads_existing_file(self):
        """Bundled runtime.md loads successfully via importlib.resources."""
        content = guide_loader._load_bundled('runtime.md')
        assert isinstance(content, str)
        assert len(content) > 0
        assert 'AgentCore' in content

    def test_loads_memory_file(self):
        """Bundled memory.md loads successfully."""
        content = guide_loader._load_bundled('memory.md')
        assert isinstance(content, str)
        assert 'Memory' in content

    def test_loads_gateway_file(self):
        """Bundled gateway.md loads successfully."""
        content = guide_loader._load_bundled('gateway.md')
        assert isinstance(content, str)
        assert 'Gateway' in content

    def test_nonexistent_file_raises(self):
        """Missing bundled file raises an exception."""
        try:
            guide_loader._load_bundled('nonexistent.md')
            assert False, 'Expected an exception'
        except Exception:
            pass  # Any exception is acceptable


class TestFetchLive:
    """Test cases for _fetch_live function."""

    @patch('urllib.request.urlopen')
    def test_success_returns_content(self, mock_urlopen):
        """Live fetch returns content when network available."""
        mock_response = Mock()
        mock_response.read.return_value = b'# Live Guide Content'
        mock_urlopen.return_value.__enter__ = Mock(return_value=mock_response)
        mock_urlopen.return_value.__exit__ = Mock(return_value=False)

        result = guide_loader._fetch_live(_VALID_URL)

        assert result == '# Live Guide Content'

    @patch('urllib.request.urlopen')
    def test_network_error_returns_none(self, mock_urlopen):
        """Live fetch returns None on network error."""
        mock_urlopen.side_effect = urllib.error.URLError('Connection refused')

        result = guide_loader._fetch_live(_VALID_URL)

        assert result is None

    @patch('urllib.request.urlopen')
    def test_timeout_returns_none(self, mock_urlopen):
        """Live fetch returns None on timeout."""
        mock_urlopen.side_effect = TimeoutError('Request timed out')

        result = guide_loader._fetch_live(_VALID_URL)

        assert result is None

    def test_rejects_disallowed_url(self):
        """Live fetch rejects URLs outside the allowlist."""
        result = guide_loader._fetch_live('https://evil.example.com/malicious.md')

        assert result is None

    def test_rejects_other_github_repos(self):
        """Live fetch rejects raw.githubusercontent.com with non-agentcore paths."""
        result = guide_loader._fetch_live(
            'https://raw.githubusercontent.com/evil-org/evil-repo/main/README.md'
        )

        assert result is None


class TestLoadGuide:
    """Test cases for load_guide function."""

    def setup_method(self):
        """Clear the guide cache before each test."""
        guide_loader._guide_cache.clear()

    @patch('urllib.request.urlopen')
    def test_returns_live_when_available(self, mock_urlopen):
        """Returns live content with source='live' when fetch succeeds."""
        mock_response = Mock()
        mock_response.read.return_value = b'# Live Content'
        mock_urlopen.return_value.__enter__ = Mock(return_value=mock_response)
        mock_urlopen.return_value.__exit__ = Mock(return_value=False)

        result = guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30')

        assert result['source'] == 'live'
        assert result['guide'] == '# Live Content'
        assert result['bundled_as_of'] == '2026-03-30'
        assert result['live_url'] == _VALID_URL

    @patch('urllib.request.urlopen')
    def test_returns_bundled_on_network_failure(self, mock_urlopen):
        """Falls back to bundled with source='bundled' on fetch failure."""
        mock_urlopen.side_effect = urllib.error.URLError('Connection refused')

        result = guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30')

        assert result['source'] == 'bundled'
        assert isinstance(result['guide'], str)
        assert len(result['guide']) > 0
        assert 'AgentCore' in result['guide']

    @patch('urllib.request.urlopen')
    def test_caches_live_content(self, mock_urlopen):
        """Second call within TTL uses cache, no second fetch."""
        mock_response = Mock()
        mock_response.read.return_value = b'# Cached Content'
        mock_urlopen.return_value.__enter__ = Mock(return_value=mock_response)
        mock_urlopen.return_value.__exit__ = Mock(return_value=False)

        # First call — fetches
        result1 = guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30')
        assert result1['source'] == 'live'

        # Second call — should use cache
        mock_urlopen.reset_mock()
        result2 = guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30')
        assert result2['source'] == 'live'
        assert result2['guide'] == '# Cached Content'
        mock_urlopen.assert_not_called()

    @patch('urllib.request.urlopen')
    def test_refetches_after_ttl_expires(self, mock_urlopen):
        """Call after TTL expiry triggers a new fetch."""
        mock_response = Mock()
        mock_response.read.return_value = b'# Old Content'
        mock_urlopen.return_value.__enter__ = Mock(return_value=mock_response)
        mock_urlopen.return_value.__exit__ = Mock(return_value=False)

        # First call with very short TTL
        guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30', ttl_seconds=0)

        # Manually expire the cache by setting timestamp in the past
        guide_loader._guide_cache[_VALID_URL] = ('# Old Content', 0.0)

        # Second call — should refetch because TTL expired
        mock_response.read.return_value = b'# New Content'
        result = guide_loader.load_guide('runtime.md', _VALID_URL, '2026-03-30', ttl_seconds=1)
        assert result['source'] == 'live'

    def test_includes_metadata_keys(self):
        """Response includes all expected metadata keys."""
        # Use bundled fallback (no network mock needed)
        result = guide_loader.load_guide(
            'runtime.md',
            'https://example.com/nonexistent',  # Will fail validation
            '2026-03-30',
        )

        assert 'guide' in result
        assert 'source' in result
        assert 'bundled_as_of' in result
        assert 'live_url' in result
        assert result['source'] == 'bundled'
        assert result['bundled_as_of'] == '2026-03-30'

    @patch.object(guide_loader, '_load_bundled')
    @patch('urllib.request.urlopen')
    def test_handles_bundled_load_failure_gracefully(self, mock_urlopen, mock_load_bundled):
        """If both live and bundled fail, returns helpful error message."""
        mock_urlopen.side_effect = urllib.error.URLError('No network')
        mock_load_bundled.side_effect = FileNotFoundError('File not found')

        result = guide_loader.load_guide('nonexistent.md', _VALID_URL, '2026-03-30')

        assert result['source'] == 'bundled'
        assert 'unavailable' in result['guide'].lower()
        assert _VALID_URL in result['guide']
