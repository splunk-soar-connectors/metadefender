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
from pydantic import model_validator
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.exceptions import ActionFailure
from soar_sdk.logging import getLogger
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..client import get_client, get_json
from ..outputs import VendorOutput, failed_result, validate_output


logger = getLogger()


class FileReputationParams(Params):
    hash: str = Param(
        description="Hash (md5, sha1, sha256)",
        primary=True,
        cef_types=["hash", "md5", "sha1", "sha256"],
    )
    additional_info: bool | None = Param(
        description="Fetch additional information about the file if available",
        default=True,
    )

    @model_validator(mode="before")
    @classmethod
    def apply_additional_info_default(cls, values: object) -> dict:
        if not isinstance(values, dict):
            raise ValueError("Expected file reputation parameters as an object")
        # The SDK fills omitted optional parameters with None before field defaults.
        return {"additional_info": True, **values}


class ArchiveEntry(VendorOutput):
    data_id: str | None
    detected_by: int | None
    display_name: str | None
    file_size: int | None
    file_type: str | None
    progress_percentage: int | None
    scan_result_i: int | None


class ExtractedFiles(VendorOutput):
    data_id: str | None
    files_in_archive: list[ArchiveEntry] | None


class FileInfo(VendorOutput):
    display_name: str | None = OutputField(example_values=["test.doc"])
    file_size: int | None = OutputField(example_values=[22528])
    file_type_category: str | None = OutputField(example_values=["D"])
    file_type_description: str | None = OutputField(
        example_values=["Microsoft Word Document"]
    )
    file_type_extension: str | None = OutputField(example_values=["docx"])
    md5: str | None = OutputField(
        cef_types=["hash", "md5"],
        example_values=["F8B03C9F5E359AA0620859CA42E59CCE"],  # pragma: allowlist secret
    )
    sha1: str | None = OutputField(
        cef_types=["hash", "sha1"],
        example_values=[
            "C46143B392F8A5B2F5B3A537C8FFF2E181DB1815",  # pragma: allowlist secret
        ],
    )
    sha256: str | None = OutputField(
        cef_types=["hash", "sha256"],
        example_values=[
            "77AB8B360C0D5BB07E61D91D7A114A813797DFA0328B90A010DFCC30CE465679"  # pragma: allowlist secret
        ],
    )
    upload_timestamp: str | None = OutputField(
        example_values=["2018-08-23T20:33:15.342Z"]
    )


class PostProcessing(VendorOutput):
    actions_failed: str | None
    actions_ran: str | None
    converted_destination: str | None
    converted_to: str | None
    copy_move_destination: str | None


class ProcessInfo(VendorOutput):
    blocked_reason: str | None
    file_type_skipped_scan: bool | None
    post_processing: PostProcessing | None
    profile: str | None
    progress_percentage: int | None = OutputField(example_values=[100])
    result: str | None
    user_agent: str | None


class Sanitized(VendorOutput):
    data_id: str | None
    reason: str | None
    result: str | None


class EngineResults(VendorOutput):
    scan_details: VendorOutput | None


class ScanResults(EngineResults):
    data_id: str | None
    progress_percentage: int | None = OutputField(example_values=[100])
    rescan_available: bool | None
    scan_all_result_a: str | None = OutputField(example_values=["No Threat Detected"])
    scan_all_result_i: int | None = OutputField(example_values=[0])
    start_time: str | None
    total_avs: int | None
    total_detected_avs: int | None
    total_time: int | None


class Votes(VendorOutput):
    down: int | None
    up: int | None


class FileReputationOutput(VendorOutput):
    additional_details: VendorOutput
    additional_info: list[str] | None
    appinfo: bool | None
    data_id: str | None
    extracted_files: ExtractedFiles | None
    file_id: str | None
    file_info: FileInfo | None
    malware_family: str | None
    parent_data_id: str | None
    process_info: ProcessInfo | None
    rest_version: str | None
    sandbox: bool | None
    sanitized: Sanitized | None
    scan_result_history_length: int | None
    scan_results: ScanResults | None
    share_file: int | None
    stored: bool | None
    threat_name: str | None
    votes: Votes | None


class FileReputationSummary(ActionOutput):
    file_result: str = OutputField(example_values=["No Threat Detected"])


def file_reputation(
    params: FileReputationParams, soar: SOARClient[FileReputationSummary], asset: Asset
):
    with get_client(asset.api_key) as client:
        try:
            response = get_json(client, "hash", params.hash)
            response["additional_details"] = additional_details = {}
            result = validate_output(FileReputationOutput, response)
        except ActionFailure as error:
            return failed_result(params, error.message)

        # Match the legacy gate before model coercion can turn a string into 100.
        progress = (response.get("process_info") or {}).get("progress_percentage")
        if progress is None:
            progress = (response.get("scan_results") or {}).get("progress_percentage")
        if progress != 100:
            return failed_result(params, "MetaDefender file scan is not complete")

        if params.additional_info:
            for info_key in result.additional_info or []:
                try:
                    additional_details[info_key] = get_json(
                        client, "hash", params.hash, info_key
                    )
                except ActionFailure:
                    logger.debug("Could not fetch additional_info for key %s", info_key)
            result.additional_details = VendorOutput.model_validate(additional_details)

    verdict = result.scan_results.scan_all_result_a if result.scan_results else None
    if not verdict:
        failure = failed_result(
            params, "MetaDefender response did not include a file scan verdict"
        )
        failure.add_data(result.model_dump(by_alias=True))
        return failure

    soar.set_summary(FileReputationSummary(file_result=verdict))
    soar.set_message(f"File result: {verdict}")
    return result


class FileReputationViewOutput(ActionOutput):
    # Parse only the engine map so unrelated fields from stored reports cannot break rendering.
    scan_results: EngineResults | None


def render_scan_details(outputs: list[FileReputationViewOutput]) -> dict:
    rows = []
    for output in outputs:
        if output.scan_results and output.scan_results.scan_details:
            rows.extend(
                detail
                for detail in (
                    output.scan_results.scan_details.model_extra or {}
                ).values()
                if isinstance(detail, dict)
            )
    return {"rows": rows}
