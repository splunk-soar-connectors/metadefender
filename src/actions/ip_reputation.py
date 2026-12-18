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
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.exceptions import ActionFailure
from soar_sdk.logging import getLogger
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..client import get_client, get_json
from ..outputs import VendorOutput, failed_result, validate_output


logger = getLogger()


class IpReputationParams(Params):
    ip: str = Param(
        description="IP address to query",
        primary=True,
        cef_types=["ip"],
        column_name="IP",
    )


class Place(VendorOutput):
    code: str | None
    name: str | None


class Location(VendorOutput):
    latitude: float | None = OutputField(example_values=[51.4964])
    longitude: float | None = OutputField(example_values=[-0.1224])


class GeoInfo(VendorOutput):
    city: Place | None
    continent: Place | None
    country: Place | None
    location: Location | None
    registered_country: Place | None
    subdivisions: list[Place] | None


class LookupSource(VendorOutput):
    assessment: str | None = OutputField(example_values=["botnet, zeus"])
    detect_time: str | None = OutputField(
        example_values=["2019-02-20T11:39:49.612487Z"]
    )
    provider: str | None = OutputField(example_values=["spamhaus.org"])
    status: int | None = OutputField(example_values=[0])
    update_time: str | None = OutputField(example_values=["2019-02-20T11:39:49.764370"])


class LookupResults(VendorOutput):
    address: str | None = OutputField(
        cef_types=["ip"], example_values=["109.229.210.250"]
    )
    detected_by: int | None = OutputField(
        example_values=[0, 1], column_name="Detected By"
    )
    start_time: str | None = OutputField(
        example_values=["2019-02-28T11:59:13.989Z"], column_name="Start Time"
    )
    sources: list[LookupSource] | None


class IpReputationOutput(VendorOutput):
    address: str | None = OutputField(example_values=["1.1.1.1"])
    geo_info: GeoInfo | None
    lookup_results: LookupResults


class IpReputationSummary(ActionOutput):
    detected_by: int = OutputField(example_values=[0, 1])


def ip_reputation(
    params: IpReputationParams, soar: SOARClient[IpReputationSummary], asset: Asset
):
    logger.progress("Querying Metadefender...")
    try:
        with get_client(asset.api_key) as client:
            result = validate_output(
                IpReputationOutput, get_json(client, "ip", params.ip)
            )
    except ActionFailure as error:
        return failed_result(params, error.message)

    detected_by = result.lookup_results.detected_by
    if detected_by is None:
        return failed_result(
            params, "MetaDefender response did not include the number of IP detections"
        )
    soar.set_summary(IpReputationSummary(detected_by=detected_by))
    soar.set_message(f"Detected by: {detected_by}")
    return result
