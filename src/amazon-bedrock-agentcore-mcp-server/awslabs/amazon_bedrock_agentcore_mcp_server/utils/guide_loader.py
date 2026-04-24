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

"""Guide content loader with fetch-with-fallback pattern.

Provides a layered content loading strategy: attempt to fetch the latest
guide content from a known URL, falling back to a bundled baseline when
the network is unavailable. Fetched content is cached in memory with a
configurable TTL.
"""

import importlib.resources
import time
import urllib.request
from ..config import doc_config
from .url_validator import validate_urls
from loguru import logger
from typing import Any, Dict, Optional


# In-memory cache: url -> (content, timestamp)
_guide_cache: Dict[str, tuple[str, float]] = {}

# Default TTL: 1 hour
DEFAULT_TTL_SECONDS = 3600


def _load_bundled(filename: str) -> str:
    """Load bundled guide content from the guides package.

    Args:
        filename: Name of the markdown file in tools/guides/.

    Returns:
        The bundled markdown content as a string.

    Raises:
        FileNotFoundError: If the bundled file does not exist.
    """
    ref = importlib.resources.files(
        'awslabs.amazon_bedrock_agentcore_mcp_server.tools.guides'
    ).joinpath(filename)
    return ref.read_text(encoding='utf-8')


def _fetch_live(url: str) -> Optional[str]:
    """Fetch live guide content from a validated URL.

    The URL is validated against the domain allowlist before fetching.
    Network errors are caught and logged, never propagated.

    Args:
        url: The URL to fetch (must pass domain validation).

    Returns:
        The fetched content as a string, or None if fetch failed.
    """
    try:
        validated = validate_urls(url)
        req = urllib.request.Request(
            validated[0],
            headers={'User-Agent': doc_config.user_agent},
        )
        with urllib.request.urlopen(req, timeout=doc_config.timeout) as resp:  # nosec
            return resp.read().decode('utf-8', errors='ignore')
    except Exception as e:
        logger.debug(f'Live guide fetch failed for {url}: {e}')
        return None


def load_guide(
    bundled_filename: str,
    live_url: str,
    bundled_as_of: str,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
) -> Dict[str, Any]:
    """Load guide content with fetch-with-fallback pattern.

    Attempts to return live content if cached and fresh, or freshly
    fetched. Falls back to bundled baseline if live fetch fails.

    Args:
        bundled_filename: Filename in tools/guides/ for the baseline.
        live_url: URL to fetch the latest version from.
        bundled_as_of: ISO date string when bundled content was last updated.
        ttl_seconds: How long to cache live content (default: 1 hour).

    Returns:
        Dict with keys:
        - guide: The guide content (str)
        - source: 'live' or 'bundled'
        - bundled_as_of: Date of bundled baseline
        - live_url: The URL that was attempted
    """
    now = time.monotonic()

    # Check in-memory cache
    cached = _guide_cache.get(live_url)
    if cached is not None:
        content, fetched_at = cached
        if (now - fetched_at) < ttl_seconds:
            return {
                'guide': content,
                'source': 'live',
                'bundled_as_of': bundled_as_of,
                'live_url': live_url,
            }

    # Attempt live fetch
    live_content = _fetch_live(live_url)
    if live_content is not None:
        _guide_cache[live_url] = (live_content, now)
        return {
            'guide': live_content,
            'source': 'live',
            'bundled_as_of': bundled_as_of,
            'live_url': live_url,
        }

    # Fall back to bundled
    try:
        bundled = _load_bundled(bundled_filename)
    except Exception as e:
        logger.error(f'Failed to load bundled guide {bundled_filename}: {e}')
        bundled = f'Guide content unavailable. See {live_url} for the latest documentation.'

    return {
        'guide': bundled,
        'source': 'bundled',
        'bundled_as_of': bundled_as_of,
        'live_url': live_url,
    }
