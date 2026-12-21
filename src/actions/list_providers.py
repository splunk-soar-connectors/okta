# Copyright (c) 2018-2026 Splunk Inc.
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

from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField, PermissiveActionOutput
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import RESULT_LIMIT_DESCRIPTION, redact_idp_credentials, result_limit, validate_choice
from ..views import display_identity_providers
from .results import retain_failure_parameters


PROVIDER_TYPES = ("SAML2", "FACEBOOK", "GOOGLE", "LINKEDIN", "MICROSOFT")


class ListProvidersParams(Params):
    query: str | None = Param(description="Find the identity providers that matches name property", required=False)
    type: str | None = Param(description="Filter IdPs by type", required=False, value_list=list(PROVIDER_TYPES))
    limit: float | None = Param(description=RESULT_LIMIT_DESCRIPTION, required=False)


class ListProvidersLinksAuthorizeHintsOutput(ActionOutput):
    allow: str | None = OutputField(example_values=["GET"])


class ListProvidersLinksAuthorizeOutput(ActionOutput):
    hints: ListProvidersLinksAuthorizeHintsOutput | None = None
    href: str | None = OutputField(
        cef_types=["url"],
        example_values=[
            "https://your-org.okta.com/oauth2/v1/authorize?idp=0oaby5kenyrbKcB3P0h7&client_id={clientId}&response_type={responseType}&response_mode={responseMode}&scope={scopes}&redirect_uri={redirectUri}&state={state}&nonce={nonce}"
        ],
    )
    templated: bool | None = OutputField(example_values=[True, False])


class ListProvidersLinksClientRedirectUriHintsOutput(ActionOutput):
    allow: str | None = OutputField(example_values=["POST"])


class ListProvidersLinksClientRedirectUriOutput(ActionOutput):
    hints: ListProvidersLinksClientRedirectUriHintsOutput | None = None
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/oauth2/v1/authorize/callback"])


class ListProvidersLinksOutput(ActionOutput):
    authorize: ListProvidersLinksAuthorizeOutput | None = None
    clientRedirectUri: ListProvidersLinksClientRedirectUriOutput | None = None


class ListProvidersPolicyAccountLinkOutput(ActionOutput):
    action: str | None = OutputField(example_values=["AUTO"])
    filter: str | None = None


class ListProvidersPolicyProvisioningConditionsDeprovisionedOutput(ActionOutput):
    action: str | None = OutputField(example_values=["NONE"])


class ListProvidersPolicyProvisioningConditionsSuspendedOutput(ActionOutput):
    action: str | None = OutputField(example_values=["NONE"])


class ListProvidersPolicyProvisioningConditionsOutput(ActionOutput):
    deprovisioned: ListProvidersPolicyProvisioningConditionsDeprovisionedOutput | None = None
    suspended: ListProvidersPolicyProvisioningConditionsSuspendedOutput | None = None


class ListProvidersPolicyProvisioningGroupsOutput(ActionOutput):
    action: str | None = OutputField(example_values=["NONE"])


class ListProvidersPolicyProvisioningOutput(ActionOutput):
    action: str | None = OutputField(example_values=["AUTO"])
    conditions: ListProvidersPolicyProvisioningConditionsOutput | None = None
    groups: ListProvidersPolicyProvisioningGroupsOutput | None = None
    profileMaster: bool | None = OutputField(example_values=[True, False])


class ListProvidersPolicySubjectUserNameTemplateOutput(ActionOutput):
    template: str | None = OutputField(example_values=["idpuser.userPrincipalName"])


class ListProvidersPolicySubjectOutput(ActionOutput):
    filter: str | None = None
    matchAttribute: str | None = None
    matchType: str | None = OutputField(example_values=["USERNAME_OR_EMAIL"])
    userNameTemplate: ListProvidersPolicySubjectUserNameTemplateOutput | None = None


class ListProvidersPolicyOutput(ActionOutput):
    accountLink: ListProvidersPolicyAccountLinkOutput | None = None
    maxClockSkew: float | None = OutputField(example_values=[0])
    provisioning: ListProvidersPolicyProvisioningOutput | None = None
    subject: ListProvidersPolicySubjectOutput | None = None


class ListProvidersProtocolCredentialsClientOutput(ActionOutput):
    client_id: str | None = OutputField(example_values=["2904b0a4-ebb7-42db-9d35-3280c656c121"])


class ListProvidersProtocolCredentialsOutput(ActionOutput):
    client: ListProvidersProtocolCredentialsClientOutput | None = None


class ListProvidersProtocolEndpointsAuthorizationOutput(ActionOutput):
    binding: str | None = OutputField(example_values=["HTTP-REDIRECT"])
    url: str | None = OutputField(cef_types=["url"], example_values=["https://login.microsoftonline.com/common/oauth2/v2.0/authorize"])


class ListProvidersProtocolEndpointsTokenOutput(ActionOutput):
    binding: str | None = OutputField(example_values=["HTTP-POST"])
    url: str | None = OutputField(cef_types=["url"], example_values=["https://login.microsoftonline.com/common/oauth2/v2.0/token"])


class ListProvidersProtocolEndpointsOutput(ActionOutput):
    authorization: ListProvidersProtocolEndpointsAuthorizationOutput | None = None
    token: ListProvidersProtocolEndpointsTokenOutput | None = None


class ListProvidersProtocolOutput(ActionOutput):
    credentials: ListProvidersProtocolCredentialsOutput | None = None
    endpoints: ListProvidersProtocolEndpointsOutput | None = None
    scopes: str | None = OutputField(cef_types=["url"], example_values=["https://graph.microsoft.com/User.Read"])
    type: str | None = OutputField(example_values=["OIDC"])


class ListProvidersOutput(PermissiveActionOutput):
    status: str | None = OutputField(example_values=["ACTIVE"], column_name="Status")
    links: ListProvidersLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2017-09-07T22:01:15.000Z"])
    id: str | None = OutputField(cef_types=["okta idps id"], example_values=["0oaby5kenyrbKcB3P0h7"])
    issuerMode: str | None = OutputField(example_values=["ORG_URL"])
    lastUpdated: str | None = OutputField(example_values=["2017-09-07T22:01:15.000Z"])
    name: str | None = OutputField(example_values=["O365-phantomcyberdev"])
    policy: ListProvidersPolicyOutput | None = None
    protocol: ListProvidersProtocolOutput | None = None
    type: str | None = OutputField(example_values=["MICROSOFT"])


class ListProvidersSummary(ActionOutput):
    num_idps: float | None = OutputField(example_values=[1, 0])


@app.action(
    description="List identity providers (IdPs) in your organization",
    action_type="investigate",
    read_only=True,
    verbose="Limit parameter is used to provide total number of identity providers to be fetched from your organization. Please provide a valid positive integer value for limit. Use the <strong>query</strong> parameter for a simple lookup of idps by name, for example when creating a people picker. The value of <strong>query</strong> is matched against <strong>name</strong>.<br>One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>READ_ONLY_ADMIN</li></ul>",
    view_handler=display_identity_providers,
    summary_type=ListProvidersSummary,
)
@retain_failure_parameters
def list_providers(params: ListProvidersParams, soar: SOARClient[ListProvidersSummary], asset: Asset) -> list[ListProvidersOutput]:
    if params.type:
        validate_choice(params.type, PROVIDER_TYPES, "type")
    limit = result_limit(params.limit)
    with connect(asset) as client:
        rows = client.paginate("/idps", limit, q=params.query, type=params.type, limit_per_page=200)
    redact_idp_credentials(rows)
    soar.set_summary(ListProvidersSummary(num_idps=len(rows)))
    soar.set_message(f"Num idps: {len(rows)}")
    return [ListProvidersOutput(**row) for row in rows]
