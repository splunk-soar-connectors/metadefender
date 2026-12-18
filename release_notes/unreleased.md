**Unreleased**

* Migrated MetaDefender to Splunk SOAR SDK 10.1.1. The app ID, asset API key setting, action identifiers, inputs, and summary fields remain compatible with existing playbooks. The SDK package requires Splunk SOAR 7.0.0 or later and uses Python 3.13 or 3.15. Python 3.14 is excluded by SDK 10.x.
* Numeric fields such as the detection count, scan progress, and scan counts are modeled as numbers. The SDK may convert numeric strings to numbers and include null values for absent modeled fields.
* Engine-specific and wildcard scan fields and individual supplemental metadata fields remain available at their existing runtime datapaths under `scan_results.scan_details` and `additional_details`. The SDK manifest no longer lists those individual fields. The file reputation widget now renders engine rows directly from the results.
* The SDK manifest lists `additional_info.*` and the standard connectivity result datapaths. It drops the bare file summary entry, some legacy field examples, and the tested-version entry, and uses default widget dimensions. `action_result.summary.file_result` remains available.
* Incomplete scans fail without result data. Completed scans with no verdict still fail and retain their report for diagnosis. Supplemental metadata is requested after the primary scan has completed.
