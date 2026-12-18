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
from soar_sdk.app import App

from .actions import register_actions
from .asset import Asset


app = App(
    name="Metadefender",
    app_type="reputation",
    logo="logo_opswatmetadefender.svg",
    logo_dark="logo_opswatmetadefender_dark.svg",
    product_vendor="OPSWAT",
    product_name="Metadefender",
    publisher="Splunk",
    appid="650d2167-b32d-4624-b5ba-374df0e6f0ea",
    fips_compliant=True,
    asset_cls=Asset,
)
register_actions(app)


if __name__ == "__main__":
    app.cli()
