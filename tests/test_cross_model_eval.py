from __future__ import annotations

import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
from scripts import cross_model_eval as MODULE


class CrossModelEvalTests(unittest.TestCase):
    def test_json_extraction_from_fence(self) -> None:
        self.assertEqual({"ok": True}, MODULE.extract_json("```json\n{\"ok\": true}\n```"))

    def test_deterministic_scoring(self) -> None:
        response = {"verdict": "DISTORTED", "ids": ["B-3"], "note": "Use 18%."}
        checks = [
            {"path": "verdict", "op": "eq", "value": "DISTORTED"},
            {"path": "ids", "op": "set_eq", "value": ["B-3"]},
            {"path": "note", "op": "contains", "value": "18%"},
        ]
        result = MODULE.score_response(response, checks)
        self.assertTrue(result["passed"])
        self.assertEqual(1.0, result["score"])

    def test_skill_context_excludes_published_tests(self) -> None:
        context = MODULE.build_skill_context("rw-claim-audit")
        self.assertNotIn("## behavior-tests.json", context)
        self.assertNotIn("## cases.md", context)
        self.assertNotIn("## references/acceptance.md", context)

    def test_default_fixtures_are_held_out_and_valid(self) -> None:
        fixtures = MODULE.load_json(MODULE.DEFAULT_FIXTURES)
        models = MODULE.load_json(MODULE.DEFAULT_MODELS)
        self.assertEqual([], MODULE.validate_inputs(fixtures, models))

    def test_grok_and_xai_api_model_configs_are_valid(self) -> None:
        fixtures = MODULE.load_json(MODULE.DEFAULT_FIXTURES)
        for filename in ("models-grok.json", "models-xai-api.json"):
            models = MODULE.load_json(MODULE.EVAL_ROOT / filename)
            self.assertEqual([], MODULE.validate_inputs(fixtures, models))

    def test_parse_grok_output_supports_wrapped_and_direct_json(self) -> None:
        wrapped = json.dumps({
            "structured_output": {"verdict": "SUPPORTED"},
            "usage": {"input_tokens": 120, "output_tokens": 24},
            "model": "grok-4.6",
        })
        output, usage, actual_models = MODULE.parse_grok_output(wrapped)
        self.assertEqual({"verdict": "SUPPORTED"}, json.loads(output))
        self.assertEqual(120, usage["input_tokens"])
        self.assertEqual(["grok-4.6"], actual_models)

        direct = json.dumps({"verdict": "DISTORTED"})
        direct_out, _, _ = MODULE.parse_grok_output(direct)
        self.assertEqual({"verdict": "DISTORTED"}, json.loads(direct_out))

    def test_run_grok_builds_headless_schema_command(self) -> None:
        fake_result = mock.Mock(
            returncode=0,
            stdout=json.dumps({"structured_output": {"ok": True}, "model": "grok-4.6"}),
            stderr="",
        )
        with (
            mock.patch.object(MODULE, "find_grok_binary", return_value="/usr/local/bin/grok"),
            mock.patch.object(MODULE.subprocess, "run", return_value=fake_result) as mocked_run,
        ):
            execution = MODULE.run_grok("grok-4.6", "Evaluate.", {"type": "object"}, 60)
        argv = mocked_run.call_args.args[0]
        self.assertEqual("/usr/local/bin/grok", argv[0])
        self.assertIn("--json-schema", argv)
        self.assertIn("--disable-web-search", argv)
        self.assertIn("--no-subagents", argv)
        self.assertEqual(0, execution["exit_code"])
        self.assertEqual({"ok": True}, json.loads(execution["output"]))

    def test_xai_api_preflight_checks_environment_key(self) -> None:
        models = [{"id": "xai-grok-4.6-api", "provider": "xai_api", "model": "grok-4.6"}]
        with mock.patch.dict(os.environ, {}, clear=True):
            missing = MODULE.provider_preflight(models)
        self.assertFalse(missing["checks"]["xai_api"]["ready"])
        self.assertTrue(missing["failures"])

        with mock.patch.dict(os.environ, {"XAI_API_KEY": "test-placeholder"}, clear=True):
            ready = MODULE.provider_preflight(models)
        self.assertTrue(ready["checks"]["xai_api"]["ready"])
        self.assertEqual([], ready["failures"])


if __name__ == "__main__":
    unittest.main()
