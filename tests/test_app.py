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
from importlib import import_module

import httpx2
import pytest
from soar_sdk.action_results import ActionResult
from soar_sdk.app_client import AppClient

from src.actions.file_reputation import FileReputationParams
from src.app import app
from src.asset import Asset
from src.client import get_client


CONNECTIVITY_MODULE = import_module("src.actions.test_connectivity")
FILE_MODULE = import_module("src.actions.file_reputation")
IP_MODULE = import_module("src.actions.ip_reputation")
TEST_VALUE = "test-key"
FILE_HASH = "a" * 32
FILE_PATH = f"/v4/hash/{FILE_HASH}"


@pytest.fixture
def mock_vendor(monkeypatch):
    requests = []

    def configure(responses):
        def respond(request):
            assert request.url.host == "api.metadefender.com"
            assert request.headers["apikey"] == TEST_VALUE
            requests.append(request.url.path)
            response = responses[request.url.path]
            if isinstance(response, Exception):
                raise response
            return response

        def get_mock_client(api_key):
            with get_client(api_key) as client:
                return httpx2.Client(
                    base_url=client.base_url,
                    auth=client.auth,
                    transport=httpx2.MockTransport(respond),
                )

        for module in (CONNECTIVITY_MODULE, FILE_MODULE, IP_MODULE):
            monkeypatch.setattr(module, "get_client", get_mock_client)

        return requests

    return configure


@pytest.fixture
def run_registered(monkeypatch):
    results = []
    monkeypatch.setattr(app.actions_manager, "add_result", results.append)
    monkeypatch.setattr(app, "_asset", Asset(api_key=TEST_VALUE), raising=False)

    def run(identifier, **kwargs):
        action = app.get_actions()[identifier]
        params = (
            action.params_class.model_validate(kwargs) if action.params_class else None
        )
        status = action(params, soar=AppClient())
        result = results.pop()
        assert not results
        assert status == result.get_status()
        return result

    return run


def test_connectivity_and_ip_reputation(mock_vendor, run_registered):
    requests = mock_vendor(
        {
            "/v4/ip/8.8.8.8": httpx2.Response(
                200,
                json={
                    "address": "8.8.8.8",
                    "lookup_results": {
                        "detected_by": "0",
                        "address": "8.8.8.8",
                        "new_vendor_field": [1],
                    },
                },
            ),
        }
    )
    assert run_registered("test_connectivity").get_status() is True
    action_result = run_registered("ip_reputation", ip="8.8.8.8")
    [result] = action_result.get_data()
    assert result["lookup_results"]["detected_by"] == 0
    assert result["lookup_results"]["new_vendor_field"] == [1]
    assert action_result.get_summary() == {"detected_by": 0}
    assert action_result.get_message() == "Detected by: 0"
    assert requests == ["/v4/ip/8.8.8.8", "/v4/ip/8.8.8.8"]


@pytest.mark.parametrize("additional_info", [True, False, None])
def test_file_reputation_preserves_dynamic_fields(
    mock_vendor, run_registered, additional_info
):
    engine_name = "Engine with Space!"
    engine_result = {
        "threat_found": "<sample>",
        "scan_time": 12,
        "provider_new_value": 42,
    }
    exif = {"ImageWidth": 400}
    requests = mock_vendor(
        {
            FILE_PATH: httpx2.Response(
                200,
                json={
                    "additional_info": ["exif", "peinfo"],
                    "scan_results": {
                        "progress_percentage": 100,
                        "scan_all_result_a": "Infected",
                        "scan_details": {engine_name: engine_result},
                    },
                },
            ),
            f"{FILE_PATH}/exif": httpx2.Response(200, json=exif),
            f"{FILE_PATH}/peinfo": httpx2.Response(404),
        }
    )
    action_result = run_registered(
        "file_reputation", hash=FILE_HASH, additional_info=additional_info
    )
    [result] = action_result.get_data()
    assert result["scan_results"]["scan_details"] == {engine_name: engine_result}
    assert result["additional_details"] == ({"exif": exif} if additional_info else {})
    assert requests == (
        [FILE_PATH, f"{FILE_PATH}/exif", f"{FILE_PATH}/peinfo"]
        if additional_info
        else [FILE_PATH]
    )
    assert action_result.get_summary() == {"file_result": "Infected"}
    assert action_result.get_message() == "File result: Infected"


def test_widget_renders_historical_and_sparse_results():
    stored = ActionResult(status=True, message="", param={"hash": FILE_HASH})
    stored.add_data(
        {
            "rest_version": 4,
            "scan_results": {
                "scan_details": {"Older engine": {"threat_found": "<sample>"}}
            },
        }
    )
    stored.add_data(
        {
            "scan_results": {
                "scan_details": {"Current engine": {"threat_found": "second report"}}
            }
        }
    )
    stored.add_data({"scan_results": None})
    context = {
        "QS": {},
        "container": 1,
        "app": 1,
        "no_connection": False,
        "google_maps_key": False,
    }
    html = FILE_MODULE.render_scan_details(
        "file_reputation",
        [({"total_objects": 1, "total_objects_successful": 1}, [stored])],
        context,
    )
    assert "&lt;sample&gt;" in html
    assert "second report" in html
    assert "Scan Time (ms)" in html
    assert context["prerender"] is True


@pytest.mark.parametrize(
    ("process_progress", "scan_progress"),
    [(20, 100), (None, None), (None, "100"), ("100", 100)],
)
def test_file_reputation_rejects_incomplete_report(
    mock_vendor, run_registered, process_progress, scan_progress
):
    mock_vendor(
        {
            FILE_PATH: httpx2.Response(
                200,
                json={
                    "process_info": {"progress_percentage": process_progress},
                    "scan_results": {
                        "progress_percentage": scan_progress,
                        "scan_all_result_a": "Infected",
                    },
                },
            )
        }
    )
    result = run_registered("file_reputation", hash=FILE_HASH)
    assert result.get_status() is False
    assert result.get_message() == "MetaDefender file scan is not complete"
    assert result.get_param() == {"hash": FILE_HASH, "additional_info": True}
    assert result.get_data() == []
    assert result.get_summary() == {}


def test_file_reputation_retains_completed_report_without_verdict(
    mock_vendor, run_registered
):
    requests = mock_vendor(
        {
            FILE_PATH: httpx2.Response(
                200,
                json={
                    "data_id": "review-report",
                    "additional_info": ["exif"],
                    "scan_results": {"progress_percentage": 100},
                },
            ),
            f"{FILE_PATH}/exif": httpx2.Response(200, json={"ImageWidth": 400}),
        }
    )
    result = run_registered("file_reputation", hash=FILE_HASH)
    assert result.get_status() is False
    assert "did not include a file scan verdict" in result.get_message()
    assert result.get_param() == {"hash": FILE_HASH, "additional_info": True}
    [report] = result.get_data()
    assert report["data_id"] == "review-report"
    assert report["additional_details"] == {"exif": {"ImageWidth": 400}}
    assert requests == [FILE_PATH, f"{FILE_PATH}/exif"]


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx2.Response(401), "Unauthorized"),
        (httpx2.Response(403), "denied the request"),
        (httpx2.Response(429), "rate limit reached"),
        (
            httpx2.Response(200, json={"lookup_results": "vendor body marker"}),
            "unexpected response structure",
        ),
        (
            httpx2.LocalProtocolError(f"Illegal header value {TEST_VALUE}"),
            "invalid characters",
        ),
    ],
)
def test_ip_failures_keep_parameter_and_omit_sensitive_diagnostics(
    mock_vendor, run_registered, response, message
):
    mock_vendor({"/v4/ip/8.8.8.8": response})
    result = run_registered("ip_reputation", ip="8.8.8.8")
    assert result.get_status() is False
    assert result.get_param() == {"ip": "8.8.8.8"}
    assert message in result.get_message()
    assert TEST_VALUE not in result.get_message()
    assert "vendor body marker" not in result.get_message()
    assert "Traceback" not in result.get_message()


def test_legacy_action_ids_and_default():
    assert set(app.get_actions()) == {
        "test_connectivity",
        "ip_reputation",
        "file_reputation",
    }
    assert FileReputationParams(hash=FILE_HASH).additional_info is True
