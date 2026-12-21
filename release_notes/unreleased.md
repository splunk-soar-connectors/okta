**Unreleased**

* Convert the Okta connector to the Splunk SOAR SDK. This app requires a SOAR deployment running Python 3.13 for apps. Existing assets must use their Okta organization's HTTPS URL.
* Add the make request action for Okta Management API calls against the configured organization.

* Clear user sessions also revokes associated OAuth and OpenID Connect tokens. Use it to retry revocation if disable user reports that suspension succeeded but revocation failed.
* Get user groups follows pagination to return the user's full membership list.
* List users, list user groups, and list providers reject explicit limits above 10,000. Use a lower limit or omit it to fetch all matching results within the pagination safeguards.
