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
import re
from pathlib import Path

from soar_sdk.views.template_renderer import get_template_renderer


TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
LEADING_HTML_COMMENTS = re.compile(r"\A\s*(?:<!--.*?-->\s*)+", re.DOTALL)


def display_identity_providers(action, all_app_runs, context):
    results = [{"data": result.get_data()} for _, action_results in all_app_runs for result in action_results]
    renderer = get_template_renderer(templates_dir=str(TEMPLATES_DIR))
    html = renderer.render_template("display_identity_providers.html", {**context, "results": results})
    context["prerender"] = True
    return LEADING_HTML_COMMENTS.sub("", html)
