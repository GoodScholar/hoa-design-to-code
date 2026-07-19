#!/usr/bin/env python3
"""Inspect a workspace and report likely UI project targets as JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


IGNORED_DIRS = {".git", ".next", ".nuxt", "build", "dist", "node_modules"}
FRAMEWORK_DEPENDENCIES = {
    "next": {"next"},
    "nuxt": {"nuxt"},
    "sveltekit": {"@sveltejs/kit"},
    "astro": {"astro"},
    "angular": {"@angular/core"},
    "expo": {"expo"},
    "react-native": {"react-native"},
    "taro": {"@tarojs/taro"},
    "uni-app": {"@dcloudio/uni-app"},
    "react": {"react", "react-dom"},
    "vue": {"vue"},
    "svelte": {"svelte"},
}
FRAMEWORK_CONFIGS = {
    "next": ("next.config.js", "next.config.mjs", "next.config.ts"),
    "nuxt": ("nuxt.config.js", "nuxt.config.mjs", "nuxt.config.ts"),
    "sveltekit": ("svelte.config.js", "svelte.config.ts"),
    "astro": ("astro.config.js", "astro.config.mjs", "astro.config.ts"),
    "angular": ("angular.json",),
    "expo": ("app.config.js", "app.config.ts"),
    "taro": ("taro.config.js", "taro.config.ts"),
    "uni-app": ("pages.json", "manifest.json"),
}


def package_manager(package: Dict[str, Any], root: Path) -> Optional[str]:
    declared = package.get("packageManager")
    if isinstance(declared, str) and declared:
        return declared.split("@", 1)[0]
    for filename, manager in (
        ("pnpm-lock.yaml", "pnpm"),
        ("yarn.lock", "yarn"),
        ("package-lock.json", "npm"),
        ("npm-shrinkwrap.json", "npm"),
        ("bun.lock", "bun"),
        ("bun.lockb", "bun"),
    ):
        if (root / filename).exists():
            return manager
    return None


def read_package(path: Path) -> Dict[str, Any]:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def framework_scores(root: Path, package: Dict[str, Any]) -> Dict[str, float]:
    dependencies = {}
    dependencies.update(package.get("dependencies") or {})
    dependencies.update(package.get("devDependencies") or {})
    scores: Dict[str, float] = {}
    for framework, required in FRAMEWORK_DEPENDENCIES.items():
        matched = required.intersection(dependencies)
        if matched:
            scores[framework] = min(0.7, 0.35 * len(matched))
    for framework, configs in FRAMEWORK_CONFIGS.items():
        if any((root / config).exists() for config in configs):
            scores[framework] = scores.get(framework, 0.0) + 0.45
    if (root / "app" / "page.tsx").exists() or (root / "src" / "app" / "page.tsx").exists():
        scores["next"] = scores.get("next", 0.0) + 0.15
    if "next" in scores:
        scores.pop("react", None)
    if "react-native" in scores:
        scores.pop("react", None)
    if "expo" in scores:
        scores.pop("react-native", None)
        scores.pop("react", None)
    if "taro" in scores:
        scores.pop("react", None)
        scores.pop("vue", None)
    if "nuxt" in scores:
        scores.pop("vue", None)
    if "sveltekit" in scores:
        scores.pop("svelte", None)
    return {name: min(score, 1.0) for name, score in scores.items()}


def framework_evidence(root: Path, package: Dict[str, Any], framework: str) -> List[str]:
    dependencies = {}
    dependencies.update(package.get("dependencies") or {})
    dependencies.update(package.get("devDependencies") or {})
    evidence = [f"dependency:{name}" for name in FRAMEWORK_DEPENDENCIES.get(framework, ()) if name in dependencies]
    evidence.extend(
        f"config:{config}"
        for config in FRAMEWORK_CONFIGS.get(framework, ())
        if (root / config).exists()
    )
    if framework == "next":
        for marker in ("app/page.tsx", "src/app/page.tsx", "pages/index.tsx", "src/pages/index.tsx"):
            if (root / marker).exists():
                evidence.append(f"source:{marker}")
    if framework == "flutter" and (root / "pubspec.yaml").exists():
        evidence.append("manifest:pubspec.yaml")
    return evidence


def package_files(root: Path) -> List[Path]:
    result: List[Path] = []
    for path in root.glob("**/package.json"):
        relative = path.relative_to(root)
        if len(relative.parts) > 4 or any(part in IGNORED_DIRS for part in relative.parts):
            continue
        result.append(path)
    return sorted(result)


def flutter_roots(root: Path) -> List[Path]:
    result = []
    for path in root.glob("**/pubspec.yaml"):
        relative = path.relative_to(root)
        if len(relative.parts) > 4 or any(part in IGNORED_DIRS for part in relative.parts):
            continue
        try:
            content = path.read_text()
        except OSError:
            continue
        if "flutter:" in content:
            result.append(path.parent)
    return sorted(result)


def taro_roots(root: Path) -> List[Path]:
    result = []
    for marker in ("project.config.json", "taro.config.js", "taro.config.ts"):
        for path in root.glob(f"**/{marker}"):
            relative = path.relative_to(root)
            if len(relative.parts) > 4 or any(part in IGNORED_DIRS for part in relative.parts):
                continue
            candidate = path.parent
            if (candidate / "config" / "index.js").exists() or marker.startswith("taro.config"):
                result.append(candidate)
    return sorted(set(result))


def uni_roots(root: Path) -> List[Path]:
    result = []
    for path in root.glob("**/pages.json"):
        relative = path.relative_to(root)
        if len(relative.parts) > 4 or any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if (path.parent / "manifest.json").exists():
            result.append(path.parent)
    return sorted(set(result))


def inspect(root: Path) -> Dict[str, Any]:
    apps = []
    root_package = read_package(root / "package.json")
    root_manager = package_manager(root_package, root)
    for package_path in package_files(root):
        app_root = package_path.parent
        package = read_package(package_path)
        scores = framework_scores(app_root, package)
        if not scores:
            continue
        framework, confidence = max(scores.items(), key=lambda item: item[1])
        apps.append(
            {
                "path": str(app_root.relative_to(root) or Path(".")),
                "framework": framework,
                "confidence": round(confidence, 2),
                "packageManager": package_manager(package, app_root) or root_manager,
                "candidates": scores,
                "evidence": {
                    name: framework_evidence(app_root, package, name)
                    for name in scores
                },
            }
        )

    known_targets = {(app["path"], app["framework"]) for app in apps}
    for app_root in flutter_roots(root):
        relative = str(app_root.relative_to(root))
        relative = relative if relative != "." else "."
        if (relative, "flutter") in known_targets:
            continue
        apps.append(
            {
                "path": relative,
                "framework": "flutter",
                "confidence": 0.95,
                "packageManager": "pub",
                "candidates": {"flutter": 0.95},
                "evidence": {"flutter": ["manifest:pubspec.yaml", "manifest:flutter-sdk"]},
            }
        )

    known_targets = {(app["path"], app["framework"]) for app in apps}
    for app_root in taro_roots(root):
        relative = str(app_root.relative_to(root))
        if (relative, "taro") in known_targets:
            continue
        apps.append(
            {
                "path": relative,
                "framework": "taro",
                "confidence": 0.85,
                "packageManager": package_manager(read_package(app_root / "package.json"), app_root) or root_manager,
                "candidates": {"taro": 0.85},
                "evidence": {
                    "taro": [
                        *[
                            f"config:{marker}"
                            for marker in ("project.config.json", "taro.config.js", "taro.config.ts")
                            if (app_root / marker).exists()
                        ],
                        *(["source:config/index.js"] if (app_root / "config" / "index.js").exists() else []),
                    ]
                },
            }
        )

    known_targets = {(app["path"], app["framework"]) for app in apps}
    for app_root in uni_roots(root):
        relative = str(app_root.relative_to(root))
        if (relative, "uni-app") in known_targets:
            continue
        apps.append(
            {
                "path": relative,
                "framework": "uni-app",
                "confidence": 0.85,
                "packageManager": package_manager(read_package(app_root / "package.json"), app_root) or root_manager,
                "candidates": {"uni-app": 0.85},
                "evidence": {"uni-app": ["config:pages.json", "config:manifest.json"]},
            }
        )

    conflicts = []
    if len(apps) > 1:
        conflicts.append("multiple-ui-targets")
    for app in apps:
        if len(app["candidates"]) > 1:
            conflicts.append(f"framework-conflict:{app['path']}")

    recommended = apps[0] if len(apps) == 1 and not conflicts else None
    return {
        "root": str(root),
        "packageManager": root_manager,
        "apps": apps,
        "recommendedTarget": recommended,
        "conflicts": conflicts,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Detect UI project targets without changing the workspace.")
    parser.add_argument("root", nargs="?", default=".", help="Workspace directory to inspect")
    parser.add_argument("--strict", action="store_true", help="Exit 3 when target conflicts are detected")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        raise SystemExit(f"Workspace does not exist or is not a directory: {root}")
    report = inspect(root)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 3 if args.strict and report["conflicts"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
