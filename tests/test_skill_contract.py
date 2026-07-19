from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE_ROOT = Path(__file__).parents[1]


class SkillContractTests(unittest.TestCase):
    def test_skill_files_are_at_installable_package_root(self) -> None:
        self.assertTrue((PACKAGE_ROOT / "SKILL.md").is_file())
        self.assertTrue((PACKAGE_ROOT / "agents" / "openai.yaml").is_file())
        self.assertTrue((PACKAGE_ROOT / "references").is_dir())
        self.assertTrue((PACKAGE_ROOT / "scripts").is_dir())

    def test_description_is_discovery_focused(self) -> None:
        text = (PACKAGE_ROOT / "SKILL.md").read_text()
        description = text.split("description:", 1)[1].split("\n---", 1)[0].strip()
        self.assertTrue(description.startswith("Use when"))
        self.assertLess(len(description), 500)

    def test_project_detector_reports_conflicts_and_package_manager(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "packageManager": "pnpm@10.0.0",
                        "dependencies": {"next": "15.0.0", "react": "19.0.0"},
                    }
                )
            )
            (root / "next.config.ts").write_text("export default {}")
            (root / "app").mkdir()
            result = subprocess.run(
                [sys.executable, str(PACKAGE_ROOT / "scripts" / "detect_project.py"), str(root)],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["packageManager"], "pnpm")
            self.assertEqual(report["recommendedTarget"]["framework"], "next")
            self.assertGreaterEqual(report["recommendedTarget"]["confidence"], 0.8)

    def test_project_detector_requires_confirmation_for_multiple_apps(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text(json.dumps({"packageManager": "pnpm@10.0.0"}))
            for name, dependency in (("admin", "next"), ("marketing", "astro")):
                app = root / name
                app.mkdir()
                (app / "package.json").write_text(json.dumps({"dependencies": {dependency: "latest"}}))
            result = subprocess.run(
                [sys.executable, str(PACKAGE_ROOT / "scripts" / "detect_project.py"), str(root)],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertIsNone(report["recommendedTarget"])
            self.assertIn("multiple-ui-targets", report["conflicts"])
            self.assertEqual({app["packageManager"] for app in report["apps"]}, {"pnpm"})

    def test_screenshot_cli_exposes_deterministic_wait_options(self) -> None:
        result = subprocess.run(
            [sys.executable, str(PACKAGE_ROOT / "scripts" / "screenshot_page.py"), "--help"],
            check=True,
            capture_output=True,
            text=True,
        )
        for flag in ("--timeout", "--wait-for", "--dpr", "--disable-animations"):
            self.assertIn(flag, result.stdout)

    def test_skill_documents_behavior_contract(self) -> None:
        text = (PACKAGE_ROOT / "SKILL.md").read_text()
        for phrase in (
            "Interaction scope",
            "Data source",
            "Responsive scope",
            "Accessibility",
            "verification.json",
            "logical px",
            "SafeArea",
            "device pixel ratio",
            "platform-neutral",
            "interaction matrix",
        ):
            self.assertIn(phrase, text)

    def test_skill_does_not_restrict_framework_families(self) -> None:
        text = (PACKAGE_ROOT / "SKILL.md").read_text()
        self.assertIn("Flutter", text)
        self.assertIn("React Native", text)
        self.assertIn("Taro", text)
        self.assertNotIn("first version focuses on Web", text)
        self.assertNotIn("Do not use for", text)

    def test_project_detector_reports_cross_platform_targets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pubspec.yaml").write_text("name: demo\nflutter:\n  uses-material-design: true\n")
            result = subprocess.run(
                [sys.executable, str(PACKAGE_ROOT / "scripts" / "detect_project.py"), str(root)],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["recommendedTarget"]["framework"], "flutter")

    def test_detector_includes_evidence_and_strict_conflict_exit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, dependency in (("web", "next"), ("mobile", "react-native")):
                app = root / name
                app.mkdir()
                (app / "package.json").write_text(json.dumps({"dependencies": {dependency: "latest"}}))
            result = subprocess.run(
                [
                    sys.executable,
                    str(PACKAGE_ROOT / "scripts" / "detect_project.py"),
                    str(root),
                    "--strict",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 3)
            report = json.loads(result.stdout)
            self.assertTrue(all(app["evidence"] for app in report["apps"]))

    def test_taro_config_without_dependency_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "project.config.json").write_text("{}")
            (root / "config").mkdir()
            (root / "config" / "index.js").write_text("defineConfig({})")
            result = subprocess.run(
                [sys.executable, str(PACKAGE_ROOT / "scripts" / "detect_project.py"), str(root)],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["recommendedTarget"]["framework"], "taro")

    def test_strict_mode_stops_for_conflicting_frameworks_in_one_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text(
                json.dumps({"dependencies": {"next": "latest", "astro": "latest"}})
            )
            result = subprocess.run(
                [
                    sys.executable,
                    str(PACKAGE_ROOT / "scripts" / "detect_project.py"),
                    str(root),
                    "--strict",
                ],
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 3)
            self.assertIn("framework-conflict:.", report["conflicts"])
            self.assertEqual(set(report["apps"][0]["evidence"]), {"next", "astro"})

    def test_same_path_with_react_and_flutter_is_a_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text(
                json.dumps({"dependencies": {"react": "latest", "react-dom": "latest"}})
            )
            (root / "pubspec.yaml").write_text("name: demo\nflutter:\n  uses-material-design: true\n")
            result = subprocess.run(
                [
                    sys.executable,
                    str(PACKAGE_ROOT / "scripts" / "detect_project.py"),
                    str(root),
                    "--strict",
                ],
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 3)
            self.assertEqual({app["framework"] for app in report["apps"]}, {"react", "flutter"})

    def test_react_native_app_json_is_not_misreported_as_expo(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "package.json").write_text(
                json.dumps({"dependencies": {"react-native": "latest"}})
            )
            (root / "app.json").write_text(json.dumps({"name": "NativeApp"}))
            result = subprocess.run(
                [sys.executable, str(PACKAGE_ROOT / "scripts" / "detect_project.py"), str(root)],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["recommendedTarget"]["framework"], "react-native")

    def test_readme_lists_non_web_frameworks(self) -> None:
        text = (PACKAGE_ROOT / "README.md").read_text()
        for framework in ("Flutter", "React Native", "Taro", "uni-app"):
            self.assertIn(framework, text)

    def test_readme_install_command_targets_skill_root(self) -> None:
        text = (PACKAGE_ROOT / "README.md").read_text()
        self.assertIn("cp SKILL.md README.md LICENSE", text)
        self.assertIn("cp -R agents references scripts", text)
        self.assertNotIn("design-to-code/design-to-code", text)

    def test_main_skill_keeps_heavy_canvas_reference_out_of_core_flow(self) -> None:
        text = (PACKAGE_ROOT / "SKILL.md").read_text()
        self.assertLess(len(text.split()), 1900)
        self.assertTrue((PACKAGE_ROOT / "references" / "canvas-fit.md").is_file())
        self.assertIn("references/canvas-fit.md", text)

    def test_regression_scenarios_cover_major_output_tracks(self) -> None:
        text = (PACKAGE_ROOT / "tests" / "scenarios.md").read_text()
        for scenario in (
            "Standalone browser preview",
            "Next.js App Router",
            "Monorepo conflict",
            "Flutter screen",
            "React Native interaction",
            "Missing visual assets",
        ):
            self.assertIn(scenario, text)


if __name__ == "__main__":
    unittest.main()
