# Copyright (c) 2026 Splunk Inc.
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
from soar_sdk.app import App

from .file_reputation import (
    FileReputationOutput,
    FileReputationSummary,
    file_reputation,
    render_scan_details,
)
from .ip_reputation import IpReputationOutput, IpReputationSummary, ip_reputation
from .test_connectivity import run_test_connectivity


def register_actions(app: App) -> None:
    app.test_connectivity()(run_test_connectivity)
    app.register_action(
        action=ip_reputation,
        identifier="ip_reputation",
        description="Gets information about an IP",
        action_type="investigate",
        read_only=True,
        render_as="table",
        output_class=IpReputationOutput,
        summary_type=IpReputationSummary,
    )
    app.register_action(
        action=file_reputation,
        identifier="file_reputation",
        description="Gets information about a hash",
        verbose="If additional_info is checked, additional_details will be populated with available data.",
        action_type="investigate",
        read_only=True,
        output_class=FileReputationOutput,
        summary_type=FileReputationSummary,
        view_handler=render_scan_details,
        view_template="scan_details.html",
    )
