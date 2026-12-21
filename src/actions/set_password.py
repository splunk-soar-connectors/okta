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
from soar_sdk.action_results import ActionOutput, ActionResult, OutputField, PermissiveActionOutput
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import path_id


class SetPasswordParams(Params):
    id: str = Param(description="ID of user", required=True, cef_types=["okta user id"], primary=True)
    new_password: str = Param(description="Password string to set", required=True, sensitive=True)


class SetPasswordLinksActivateOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uvgl84d0wO31Lr60h7/lifecycle/activate"])
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksChangePasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/credentials/change_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksChangeRecoveryQuestionOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/credentials/change_recovery_question"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksDeactivateOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/lifecycle/deactivate"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksExpirePasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/lifecycle/expire_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksForgotPasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/credentials/forgot_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksResetPasswordOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/lifecycle/reset_password"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksSchemaOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/meta/schemas/user/oscaa8hod6wG1QvhR0h7"])


class SetPasswordLinksSelfOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7"])


class SetPasswordLinksSuspendOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uaa8hodkEIHTO1s0h7/lifecycle/suspend"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksTypeOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/meta/types/user/otyaa8hod6wG1QvhR0h7"])


class SetPasswordLinksUnsuspendOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00ugdwq3wbdAwsSQA0h7/lifecycle/unsuspend"]
    )
    method: str | None = OutputField(example_values=["POST"])


class SetPasswordLinksOutput(ActionOutput):
    activate: SetPasswordLinksActivateOutput | None = None
    changePassword: SetPasswordLinksChangePasswordOutput | None = None
    changeRecoveryQuestion: SetPasswordLinksChangeRecoveryQuestionOutput | None = None
    deactivate: SetPasswordLinksDeactivateOutput | None = None
    expirePassword: SetPasswordLinksExpirePasswordOutput | None = None
    forgotPassword: SetPasswordLinksForgotPasswordOutput | None = None
    resetPassword: SetPasswordLinksResetPasswordOutput | None = None
    schema_link: SetPasswordLinksSchemaOutput | None = OutputField(alias="schema")
    self: SetPasswordLinksSelfOutput | None = None
    suspend: SetPasswordLinksSuspendOutput | None = None
    type: SetPasswordLinksTypeOutput | None = None
    unsuspend: SetPasswordLinksUnsuspendOutput | None = None


class SetPasswordCredentialsEmailsOutput(ActionOutput):
    status: str | None = OutputField(example_values=["VERIFIED"])
    type: str | None = OutputField(example_values=["PRIMARY"])
    value: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])


class SetPasswordCredentialsProviderOutput(ActionOutput):
    name: str | None = OutputField(example_values=["OKTA"])
    type: str | None = OutputField(example_values=["OKTA"])


class SetPasswordCredentialsRecoveryQuestionOutput(ActionOutput):
    question: str | None = OutputField(example_values=["What is the name of your first stuffed animal?"])


class SetPasswordCredentialsOutput(ActionOutput):
    emails: list[SetPasswordCredentialsEmailsOutput] | None = None
    provider: SetPasswordCredentialsProviderOutput | None = None
    recovery_question: SetPasswordCredentialsRecoveryQuestionOutput | None = None


class SetPasswordProfileOutput(ActionOutput):
    firstName: str | None = OutputField(example_values=["First Name"], column_name="First Name")
    lastName: str | None = OutputField(example_values=["Last Name"], column_name="Last Name")
    email: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"], column_name="Email")
    city: str | None = OutputField(example_values=["Palo Alto"])
    department: str | None = OutputField(example_values=["Human Resources"])
    displayName: str | None = OutputField(example_values=["First Last"])
    login: str | None = OutputField(cef_types=["user name"], example_values=["test@splunk.com"])
    middleName: str | None = OutputField(example_values=["Middle"])
    mobilePhone: str | None = None
    nickName: str | None = None
    secondEmail: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])
    streetAddress: str | None = OutputField(example_values=["123 Anystreet"])
    title: str | None = OutputField(example_values=["Software Engineer"])


class SetPasswordTypeOutput(ActionOutput):
    id: str | None = OutputField(example_values=["otyaa8hod6wG1QvhR0h7"])


class SetPasswordOutput(PermissiveActionOutput):
    id: str | None = OutputField(cef_types=["okta user id"], example_values=["00uaa8hodkEIHTO1s0h7"], column_name="ID")
    profile: SetPasswordProfileOutput | None = None
    links: SetPasswordLinksOutput | None = OutputField(alias="_links")
    activated: str | None = OutputField(example_values=["2018-09-27T10:27:52.000Z"])
    created: str | None = OutputField(example_values=["2017-04-26T01:37:30.000Z"])
    credentials: SetPasswordCredentialsOutput | None = None
    lastLogin: str | None = OutputField(example_values=["2018-10-01T07:17:10.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2018-10-09T08:58:22.000Z"])
    passwordChanged: str | None = OutputField(example_values=["2018-10-09T08:58:22.000Z"])
    status: str | None = OutputField(example_values=["ACTIVE", "SUSPENDED"])
    statusChanged: str | None = OutputField(example_values=["2018-10-09T08:58:22.000Z"])
    type: SetPasswordTypeOutput | None = None


@app.action(
    description="Set the password of a user without validating existing credentials",
    action_type="contain",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li></ul>",
    render_as="table",
    output_class=SetPasswordOutput,
)
def set_password(params: SetPasswordParams, soar: SOARClient, asset: Asset):
    payload = {"credentials": {"password": {"value": params.new_password}}}
    try:
        with connect(asset) as client:
            row = client.get_object(f"/users/{path_id(params.id)}", method="POST", json=payload)
    except ActionFailure as exc:
        return ActionResult(False, exc.message, {"id": params.id})
    soar.set_message("Successfully set user password")
    return SetPasswordOutput(**row)
