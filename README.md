# Metadefender

Publisher: Splunk <br>
Connector Version: 2.0.10 <br>
Product Vendor: OPSWAT <br>
Product Name: Metadefender <br>
Minimum Product Version: 7.0.0

This app connects to OPSWAT Metadefender for performing investigative actions pertaining to reputation checking for ip and file

### Configuration variables

This table lists the configuration variables required to operate Metadefender. These variables are specified when configuring a Metadefender asset in Splunk SOAR.

VARIABLE | REQUIRED | TYPE | DESCRIPTION
-------- | -------- | ---- | -----------
**api_key** | required | password | API key |

### Supported Actions

[test connectivity](#action-test-connectivity) - Validates the asset configuration for connectivity. <br>
[ip reputation](#action-ip-reputation) - Gets information about an IP <br>
[file reputation](#action-file-reputation) - Gets information about a hash

## action: 'test connectivity'

Validates the asset configuration for connectivity.

Type: **test** <br>
Read only: **True**

Basic test for app.

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'ip reputation'

Gets information about an IP

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**ip** | required | IP address to query | string | `ip` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.ip | string | `ip` | |
action_result.data.\*.address | string | | 1.1.1.1 |
action_result.data.\*.geo_info.city.code | string | | |
action_result.data.\*.geo_info.city.name | string | | |
action_result.data.\*.geo_info.continent.code | string | | |
action_result.data.\*.geo_info.continent.name | string | | |
action_result.data.\*.geo_info.country.code | string | | |
action_result.data.\*.geo_info.country.name | string | | |
action_result.data.\*.geo_info.location.latitude | numeric | | 51.4964 |
action_result.data.\*.geo_info.location.longitude | numeric | | -0.1224 |
action_result.data.\*.geo_info.registered_country.code | string | | |
action_result.data.\*.geo_info.registered_country.name | string | | |
action_result.data.\*.geo_info.subdivisions.\*.code | string | | |
action_result.data.\*.geo_info.subdivisions.\*.name | string | | |
action_result.data.\*.lookup_results.address | string | `ip` | 109.229.210.250 |
action_result.data.\*.lookup_results.detected_by | numeric | | 0 1 |
action_result.data.\*.lookup_results.start_time | string | | 2019-02-28T11:59:13.989Z |
action_result.data.\*.lookup_results.sources.\*.assessment | string | | botnet, zeus |
action_result.data.\*.lookup_results.sources.\*.detect_time | string | | 2019-02-20T11:39:49.612487Z |
action_result.data.\*.lookup_results.sources.\*.provider | string | | spamhaus.org |
action_result.data.\*.lookup_results.sources.\*.status | numeric | | 0 |
action_result.data.\*.lookup_results.sources.\*.update_time | string | | 2019-02-20T11:39:49.764370 |
action_result.summary.detected_by | numeric | | 0 1 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'file reputation'

Gets information about a hash

Type: **investigate** <br>
Read only: **True**

If additional_info is checked, additional_details will be populated with available data.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**hash** | required | Hash (md5, sha1, sha256) | string | `hash` `md5` `sha1` `sha256` |
**additional_info** | optional | Fetch additional information about the file if available | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.hash | string | `hash` `md5` `sha1` `sha256` | |
action_result.parameter.additional_info | boolean | | |
action_result.data.\*.additional_info.\* | string | | |
action_result.data.\*.appinfo | boolean | | True False |
action_result.data.\*.data_id | string | | |
action_result.data.\*.extracted_files.data_id | string | | |
action_result.data.\*.extracted_files.files_in_archive.\*.data_id | string | | |
action_result.data.\*.extracted_files.files_in_archive.\*.detected_by | numeric | | |
action_result.data.\*.extracted_files.files_in_archive.\*.display_name | string | | |
action_result.data.\*.extracted_files.files_in_archive.\*.file_size | numeric | | |
action_result.data.\*.extracted_files.files_in_archive.\*.file_type | string | | |
action_result.data.\*.extracted_files.files_in_archive.\*.progress_percentage | numeric | | |
action_result.data.\*.extracted_files.files_in_archive.\*.scan_result_i | numeric | | |
action_result.data.\*.file_id | string | | |
action_result.data.\*.file_info.display_name | string | | test.doc |
action_result.data.\*.file_info.file_size | numeric | | 22528 |
action_result.data.\*.file_info.file_type_category | string | | D |
action_result.data.\*.file_info.file_type_description | string | | Microsoft Word Document |
action_result.data.\*.file_info.file_type_extension | string | | docx |
action_result.data.\*.file_info.md5 | string | `hash` `md5` | F8B03C9F5E359AA0620859CA42E59CCE |
action_result.data.\*.file_info.sha1 | string | `hash` `sha1` | C46143B392F8A5B2F5B3A537C8FFF2E181DB1815 |
action_result.data.\*.file_info.sha256 | string | `hash` `sha256` | 77AB8B360C0D5BB07E61D91D7A114A813797DFA0328B90A010DFCC30CE465679 |
action_result.data.\*.file_info.upload_timestamp | string | | 2018-08-23T20:33:15.342Z |
action_result.data.\*.malware_family | string | | |
action_result.data.\*.parent_data_id | string | | |
action_result.data.\*.process_info.blocked_reason | string | | |
action_result.data.\*.process_info.file_type_skipped_scan | boolean | | True False |
action_result.data.\*.process_info.post_processing.actions_failed | string | | |
action_result.data.\*.process_info.post_processing.actions_ran | string | | |
action_result.data.\*.process_info.post_processing.converted_destination | string | | |
action_result.data.\*.process_info.post_processing.converted_to | string | | |
action_result.data.\*.process_info.post_processing.copy_move_destination | string | | |
action_result.data.\*.process_info.profile | string | | |
action_result.data.\*.process_info.progress_percentage | numeric | | 100 |
action_result.data.\*.process_info.result | string | | |
action_result.data.\*.process_info.user_agent | string | | |
action_result.data.\*.rest_version | string | | |
action_result.data.\*.sandbox | boolean | | True False |
action_result.data.\*.sanitized.data_id | string | | |
action_result.data.\*.sanitized.reason | string | | |
action_result.data.\*.sanitized.result | string | | |
action_result.data.\*.scan_result_history_length | numeric | | |
action_result.data.\*.scan_results.data_id | string | | |
action_result.data.\*.scan_results.progress_percentage | numeric | | 100 |
action_result.data.\*.scan_results.rescan_available | boolean | | True False |
action_result.data.\*.scan_results.scan_all_result_a | string | | No Threat Detected |
action_result.data.\*.scan_results.scan_all_result_i | numeric | | 0 |
action_result.data.\*.scan_results.start_time | string | | |
action_result.data.\*.scan_results.total_avs | numeric | | |
action_result.data.\*.scan_results.total_detected_avs | numeric | | |
action_result.data.\*.scan_results.total_time | numeric | | |
action_result.data.\*.share_file | numeric | | |
action_result.data.\*.stored | boolean | | True False |
action_result.data.\*.threat_name | string | | |
action_result.data.\*.votes.down | numeric | | |
action_result.data.\*.votes.up | numeric | | |
action_result.summary.file_result | string | | No Threat Detected |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

______________________________________________________________________

Auto-generated Splunk SOAR Connector documentation.

Copyright 2026 Splunk Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and limitations under the License.
