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
from ..client import object_rows, path_id
from .results import retain_failure_parameters


class GetUserParams(Params):
    user_id: str = Param(description="User ID", required=True, cef_types=["okta user id"], primary=True)


class GetUserLinksActivateOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugfn1pbgCsesAga0h7/lifecycle/activate"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksChangePasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/credentials/change_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksChangeRecoveryQuestionOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/credentials/change_recovery_question"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksDeactivateOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uf6qknlgEVQhDIF0h7/lifecycle/deactivate"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksExpirePasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/lifecycle/expire_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksForgotPasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/credentials/forgot_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksReactivateOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/lifecycle/reactivate"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksResetFactorsOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/lifecycle/reset_factors"])
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksResetPasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uf6qknlgEVQhDIF0h7/lifecycle/reset_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksSchemaOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/meta/schemas/user/oscaa8hod6wG1QvhR0h7"])


class GetUserLinksSelfOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugfn1pbgCsesAga0h7"])


class GetUserLinksSuspendOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uf6qknlgEVQhDIF0h7/lifecycle/suspend"]
    )
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksTypeOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/meta/types/user/otyaa8hod6wG1QvhR0h7"])


class GetUserLinksUnsuspendOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uvgl84d0wO31Lr60h7/lifecycle/unsuspend"])
    method: str | None = OutputField(example_values=["POST"])


class GetUserLinksOutput(ActionOutput):
    activate: GetUserLinksActivateOutput | None = None
    changePassword: GetUserLinksChangePasswordOutput | None = None
    changeRecoveryQuestion: GetUserLinksChangeRecoveryQuestionOutput | None = None
    deactivate: GetUserLinksDeactivateOutput | None = None
    expirePassword: GetUserLinksExpirePasswordOutput | None = None
    forgotPassword: GetUserLinksForgotPasswordOutput | None = None
    reactivate: GetUserLinksReactivateOutput | None = None
    resetFactors: GetUserLinksResetFactorsOutput | None = None
    resetPassword: GetUserLinksResetPasswordOutput | None = None
    schema_link: GetUserLinksSchemaOutput | None = OutputField(alias="schema")
    self: GetUserLinksSelfOutput | None = None
    suspend: GetUserLinksSuspendOutput | None = None
    type: GetUserLinksTypeOutput | None = None
    unsuspend: GetUserLinksUnsuspendOutput | None = None


class GetUserCredentialsEmailsOutput(ActionOutput):
    status: str | None = OutputField(example_values=["VERIFIED"])
    type: str | None = OutputField(example_values=["PRIMARY"])
    value: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])


class GetUserCredentialsProviderOutput(ActionOutput):
    name: str | None = OutputField(example_values=["OKTA"])
    type: str | None = OutputField(example_values=["OKTA"])


class GetUserCredentialsRecoveryQuestionOutput(ActionOutput):
    question: str | None = OutputField(example_values=["What is your favorite color?"])


class GetUserCredentialsOutput(ActionOutput):
    emails: list[GetUserCredentialsEmailsOutput] | None = None
    provider: GetUserCredentialsProviderOutput | None = None
    recovery_question: GetUserCredentialsRecoveryQuestionOutput | None = None


class GetUserProfileOutput(ActionOutput):
    displayName: str | None = OutputField(example_values=["First Last"], column_name="Display Name")
    title: str | None = OutputField(example_values=["Software Engineer"], column_name="Title")
    firstName: str | None = OutputField(example_values=["First"], column_name="First Name")
    lastName: str | None = OutputField(example_values=["Last"], column_name="Last Name")
    email: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"], column_name="Email")
    city: str | None = OutputField(example_values=["Palo Alto"])
    department: str | None = OutputField(example_values=["Human Resources"])
    login: str | None = OutputField(cef_types=["user name"], example_values=["test@splunk.com"])
    middleName: str | None = OutputField(example_values=["Middle"])
    mobilePhone: str | None = None
    nickName: str | None = None
    secondEmail: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])
    streetAddress: str | None = OutputField(example_values=["123 Anystreet"])


class GetUserTypeOutput(ActionOutput):
    id: str | None = OutputField(example_values=["otyaa8hod6wG1QvhR0h7"])


class GetUserOutput(PermissiveActionOutput):
    status: str | None = OutputField(example_values=["ACTIVE", "PROVISIONED", "STAGED"], column_name="Status")
    profile: GetUserProfileOutput | None = None
    id: str | None = OutputField(cef_types=["okta user id"], example_values=["00ugfn1pbgCsesAga0h7"], column_name="ID")
    links: GetUserLinksOutput | None = OutputField(alias="_links")
    activated: str | None = OutputField(example_values=["2018-05-25T21:01:55.000Z"])
    created: str | None = OutputField(example_values=["2018-10-01T07:20:36.000Z"])
    credentials: GetUserCredentialsOutput | None = None
    lastLogin: str | None = OutputField(example_values=["2018-10-09T00:20:11.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2018-10-01T07:20:36.000Z"])
    passwordChanged: str | None = OutputField(example_values=["2018-10-09T00:20:11.000Z"])
    statusChanged: str | None = OutputField(example_values=["2018-09-27T10:27:52.000Z"])
    type: GetUserTypeOutput | None = None


@app.action(
    description="Get information about a user",
    action_type="investigate",
    read_only=True,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>APP_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li><li>GROUP_MEMBERSHIP_ADMIN</li><li>READ_ONLY_ADMIN</li><li>API_ACCESS_MANAGEMENT_ADMIN</li></ul>",
    render_as="table",
)
@retain_failure_parameters
def get_user(params: GetUserParams, soar: SOARClient, asset: Asset) -> list[GetUserOutput]:
    with connect(asset) as client:
        rows = object_rows(client.get_json(f"/users/{path_id(params.user_id)}"), allow_object=True)
    soar.set_message("Successfully retrieved user")
    return [GetUserOutput(**row) for row in rows]
