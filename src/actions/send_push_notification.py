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

import time

from soar_sdk.action_results import ActionOutput, ActionResult, OutputField, PermissiveActionOutput
from soar_sdk.logging import getLogger
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import OktaError, object_rows, path_id, resource_path, validate_choice
from .results import retain_failure_parameters


FACTOR_TYPES = ("push", "sms (not yet implemented)", "token:software:totp (not yet implemented)")


class SendPushNotificationParams(Params):
    email: str = Param(
        description="Okta User id, email address, or username",
        required=True,
        cef_types=["okta user id", "okta email address", "okta username", "user name", "email"],
        primary=True,
        column_name="User",
    )
    factortype: str = Param(
        description="Okta Factor Type",
        required=True,
        default="push",
        value_list=list(FACTOR_TYPES),
    )


class SendPushNotificationLinksActivateOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=["https://your-org.okta.com/api/v1/users/00uw82w5q56RZvUYK0h7/factors/mblwbi82gd6xSc4Cv0h7/lifecycle/activate"]
    )


class SendPushNotificationLinksCancelOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=[
            "https://test.okta.com/api/v1/users/00uwd6q3pq9glsd4y0h7/factors/opfxrtgfpsdvlnBMb10h7/transactions/v2qwt.OkKjplesRECb9iDlchH6eg"
        ]
    )


class SendPushNotificationLinksFactorOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://test.okta.com/api/v1/users/00plrdygpq950Wt4y0h7/factors/opfx5ppoleDlnBMb10h7"])


class SendPushNotificationLinksPollOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=[
            "https://test.okta.com/api/v1/users/00uwd6wesd950Wt4y0h7/factors/opfx5wiuhyDlnBMb10h7/transactions/v2mst.OkKjcB4cRwsbniDlchH6eg"
        ]
    )


class SendPushNotificationLinksResendOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=["https://your-org.okta.com/api/v1/users/00uw82w5q56RZvUYK0h7/factors/mblwbi82gd6xSc4Cv0h7/resend"]
    )
    name: str | None = OutputField(example_values=["sms"])


class SendPushNotificationLinksSelfOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uw82w5q56RZvUYK0h7/factors/mblwbi82gd6xSc4Cv0h7"])


class SendPushNotificationLinksUserOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uw82w5q56RZvUYK0h7"])


class SendPushNotificationLinksVerifyOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=["https://your-org.okta.com/api/v1/users/00uw82w5q56RZvUYK0h7/factors/opfwbi0w6kZD0l8Fn0h7/verify"]
    )


class SendPushNotificationLinksOutput(ActionOutput):
    activate: SendPushNotificationLinksActivateOutput | None = None
    cancel: SendPushNotificationLinksCancelOutput | None = None
    factor: SendPushNotificationLinksFactorOutput | None = None
    poll: SendPushNotificationLinksPollOutput | None = None
    resend: list[SendPushNotificationLinksResendOutput] | None = None
    self: SendPushNotificationLinksSelfOutput | None = None
    user: SendPushNotificationLinksUserOutput | None = None
    verify: SendPushNotificationLinksVerifyOutput | None = None


class SendPushNotificationProfileKeysOutput(ActionOutput):
    e: str | None = OutputField(example_values=["AQAB"])
    kid: str | None = OutputField(example_values=["default"])
    kty: str | None = OutputField(example_values=["RSA"])
    n: str | None = None
    use: str | None = OutputField(example_values=["sig"])


class SendPushNotificationProfileOutput(ActionOutput):
    credentialId: str | None = OutputField(example_values=["test@example.com"])
    deviceType: str | None = OutputField(example_values=["SmartPhone_Android"])
    keys: list[SendPushNotificationProfileKeysOutput] | None = None
    name: str | None = OutputField(example_values=["test"])
    phoneNumber: str | None = None
    platform: str | None = OutputField(example_values=["ANDROID"])
    version: str | None = OutputField(example_values=["28"])


class SendPushNotificationOutput(PermissiveActionOutput):
    links: SendPushNotificationLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2021-01-11T07:25:35.000Z"])
    expiresAt: str | None = OutputField(example_values=["2022-05-25T14:15:27.000Z"])
    factorResult: str | None = OutputField(example_values=["SUCCESS"])
    factorType: str | None = OutputField(example_values=["sms"])
    id: str | None = OutputField(example_values=["mblwbi82gd6xSc4Cv0h7"])
    lastUpdated: str | None = OutputField(example_values=["2021-01-11T07:25:35.000Z"])
    profile: SendPushNotificationProfileOutput | None = None
    provider: str | None = OutputField(example_values=["OKTA"])
    status: str | None = OutputField(example_values=["PENDING_ACTIVATION"])
    vendorName: str | None = OutputField(example_values=["OKTA"])


class SendPushNotificationSummaryResultLinksCancelOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=[
            "https://test.okta.com/api/v1/users/00uwwww3pq950Wt4y0h7/factors/opfwwwixcyDlnBMb10h7/transactions/v2mtt.OkKjcwwwwECb9iDlchH6eg"
        ]
    )


class SendPushNotificationSummaryResultLinksFactorOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://test.okta.com/api/v1/users/00plrdygpq950Wt4y0h7/factors/opfx5ppoleDlnBMb10h7"])


class SendPushNotificationSummaryResultLinksPollOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=[
            "https://dev-567809.oktapreview.com/api/v1/users/00uwwww3pq950Wt4y0h7/factors/opfx5piwwwDlnBMb10h7/transactions/vert.OkKjcB4cRECb9egrddeg"
        ]
    )


class SendPushNotificationSummaryResultLinksVerifyOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=["https://test.okta.com/api/v1/users/00plrdygpq950Wt4y0h7/factors/opfx5ppoleDlnBMb10h7/verify"]
    )


class SendPushNotificationSummaryResultLinksOutput(ActionOutput):
    cancel: SendPushNotificationSummaryResultLinksCancelOutput | None = None
    factor: SendPushNotificationSummaryResultLinksFactorOutput | None = None
    poll: SendPushNotificationSummaryResultLinksPollOutput | None = None
    verify: SendPushNotificationSummaryResultLinksVerifyOutput | None = None


class SendPushNotificationSummaryResultProfileKeysOutput(ActionOutput):
    e: str | None = OutputField(example_values=["AQAB"])
    kid: str | None = OutputField(example_values=["default"])
    kty: str | None = OutputField(example_values=["RSA"])
    n: str | None = None
    use: str | None = OutputField(example_values=["sig"])


class SendPushNotificationSummaryResultProfileOutput(ActionOutput):
    credentialId: str | None = OutputField(example_values=["test@example.com"])
    deviceType: str | None = OutputField(example_values=["SmartPhone_Android"])
    keys: list[SendPushNotificationSummaryResultProfileKeysOutput] | None = None
    name: str | None = OutputField(example_values=["AC2001"])
    platform: str | None = OutputField(example_values=["ANDROID"])
    version: str | None = OutputField(example_values=["29"])


class SendPushNotificationSummaryResultOutput(ActionOutput):
    factorResult: str | None = OutputField(example_values=["WAITING", "REJECTED", "SUCCESS", "TIMEOUT"], column_name="Result")
    links: SendPushNotificationSummaryResultLinksOutput | None = OutputField(alias="_links")
    expiresAt: str | None = OutputField(example_values=["2022-05-25T14:15:27.000Z"])
    profile: SendPushNotificationSummaryResultProfileOutput | None = None


class SendPushNotificationSummary(PermissiveActionOutput):
    result: SendPushNotificationSummaryResultOutput | None = None


@app.action(
    description="Validate the user prompt with push notification",
    action_type="contain",
    read_only=False,
    verbose='The action has not yet been implemented for the "sms" and the "token:software:totp" factortypes.<br>Currently, the action would generate a new OTP for the "sms" factortype and will not verify it.<br>The action would fail for the "token:software:totp" factortype as it has not yet been implemented.<br>One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li></ul>',
    render_as="table",
    summary_type=SendPushNotificationSummary,
    output_class=SendPushNotificationOutput,
)
@retain_failure_parameters
def send_push_notification(params: SendPushNotificationParams, asset: Asset):
    validate_choice(params.factortype, FACTOR_TYPES, "factortype")
    factor_type = params.factortype.removesuffix(" (not yet implemented)")
    with connect(asset) as client:
        user = client.get_object(f"/users/{path_id(params.email)}")
        user_id = user.get("id")
        if not isinstance(user_id, str):
            raise OktaError("Okta's user response did not include a user ID.")
        factors = object_rows(client.get_json(f"/users/{path_id(user_id)}/factors"), allow_object=True)
        verify_path = None
        for factor in factors:
            if factor.get("factorType") == factor_type:
                verify_path = resource_path(factor, "verify") or verify_path
        if not verify_path:
            raise OktaError(f"Please configure factor_type '{factor_type}' for the user '{user_id}'")

        challenge = client.get_object(verify_path, method="POST")
        transaction = resource_path(challenge, "poll")
        if not transaction:
            if factor_type != "push":
                raise OktaError(f"The action has not yet been implemented for the '{factor_type}' factortype workflow")
            raise OktaError("Error occurred while fetching the polling link for the 'push' factortype workflow")

        logger = getLogger()
        for remaining in range(24, -1, -1):
            time.sleep(5)
            logger.progress(f"{remaining} - Awaiting Okta Push response")
            acknowledgment = client.get_object(transaction)
            factor_result = acknowledgment.get("factorResult")
            if factor_result in ("TIMEOUT", "REJECTED", "SUCCESS"):
                break

    succeeded = factor_result == "SUCCESS"
    message = "Successfully sent push notification" if succeeded else f"Okta push verification did not succeed: {factor_result or 'NO_RESULT'}"
    result = ActionResult(succeeded, message, params.model_dump())
    result.set_summary({"result": acknowledgment})
    result.add_data(acknowledgment)
    for factor in factors:
        result.add_data(factor)
    return result
