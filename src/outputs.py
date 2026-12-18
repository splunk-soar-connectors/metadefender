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
from pydantic import ConfigDict, ValidationError, model_validator
from soar_sdk.action_results import ActionOutput, ActionResult
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Params


class VendorOutput(ActionOutput):
    # Keep vendor-supplied fields available to existing playbooks.
    model_config = ConfigDict(extra="allow")

    @model_validator(mode="before")
    @classmethod
    def require_object(cls, values: object) -> dict:
        # The SDK fills optional fields before checking the vendor's nested shape.
        if not isinstance(values, dict):
            raise ValueError("Expected a MetaDefender response object")
        return values


def validate_output[Output: VendorOutput](
    model: type[Output], response: dict
) -> Output:
    try:
        return model.model_validate(response)
    except ValidationError:
        raise ActionFailure(
            "MetaDefender returned an unexpected response structure"
        ) from None


def failed_result(params: Params, message: str) -> ActionResult:
    return ActionResult(status=False, message=message, param=params.model_dump())
