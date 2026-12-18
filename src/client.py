# Copyright (c) 2016-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
#
#
from urllib.parse import quote

import httpx2
from soar_sdk.auth import StaticTokenAuth
from soar_sdk.exceptions import ActionFailure


def get_client(api_key: str) -> httpx2.Client:
    return httpx2.Client(
        base_url="https://api.metadefender.com/v4/",
        auth=StaticTokenAuth(api_key, header_name="apikey", token_type=""),
        timeout=30,
    )


def get_json(client: httpx2.Client, *path_segments: str) -> dict:
    if any(segment in {"", ".", ".."} for segment in path_segments):
        raise ActionFailure("Invalid MetaDefender request path")
    path = "/".join(quote(segment, safe="") for segment in path_segments)
    try:
        response = client.get(path)
    except (httpx2.LocalProtocolError, UnicodeError):
        raise ActionFailure(
            "Could not send the MetaDefender request. Check the API key for invalid characters."
        ) from None
    except httpx2.RequestError as error:
        raise ActionFailure(
            f"Could not complete rest call ({type(error).__name__})"
        ) from None

    if response.status_code == 429:
        raise ActionFailure(
            "MetaDefender API rate limit reached. Retry after the limit resets."
        )
    if response.status_code == 403:
        raise ActionFailure(
            "MetaDefender denied the request (HTTP 403). Check the API key permissions and license."
        )
    if not response.is_success:
        raise ActionFailure(f"Response failed. {response.reason_phrase}")

    try:
        result = response.json()
    except ValueError as error:
        raise ActionFailure("Could not convert response to JSON") from error
    if not isinstance(result, dict):
        raise ActionFailure(
            "MetaDefender returned a JSON response that was not an object"
        )
    return result
