# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import json
import tomllib
from pathlib import Path

from soar_sdk.app import App
from soar_sdk.asset import AssetField, BaseAsset
from soar_sdk.logging import getLogger

from .client import OktaClient


class Asset(BaseAsset):
    base_url: str = AssetField(description="Your organization's HTTPS URL. Example: https://your-org.okta.com", required=True)
    api_key: str = AssetField(description="API token", required=True, sensitive=True)
    verify_server_cert: bool | None = AssetField(description="Verify server certificate", default=True)


app = App(
    name="Okta",
    appid="8650fa8a-fdb1-4563-9aad-53d8b6cfab6b",
    app_type="identity management",
    product_vendor="Okta",
    product_name="Okta",
    publisher="Splunk",
    logo="logo_okta.svg",
    logo_dark="logo_okta_dark.svg",
    fips_compliant=True,
    min_phantom_version="8.6.0",
    python_version="3.13",
    asset_cls=Asset,
)


def app_version() -> str:
    root = Path(__file__).resolve().parents[1]
    manifest = root / "manifest.json"
    if manifest.is_file():
        return json.loads(manifest.read_text(encoding="utf-8"))["app_version"]
    return tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def connect(asset: Asset, *, require_verification: bool = False, timeout: int = 30) -> OktaClient:
    verify = require_verification or asset.verify_server_cert is not False
    return OktaClient(asset.base_url, asset.api_key, verify, app_version(), timeout=timeout)


@app.test_connectivity()
def test_connectivity(asset: Asset) -> None:
    """Validate the asset configuration for connectivity using supplied configuration."""
    logger = getLogger()
    logger.progress("Connecting to endpoint /users/me to test connectivity")
    with connect(asset) as client:
        client.get_object("/users/me")
    logger.progress("Test Connectivity Passed")


from . import actions  # noqa: F401
