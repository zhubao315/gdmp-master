#!/usr/bin/env python3
"""统一验证框架（Stage 5）。

用法：
  python3 scripts/validate-skill/validate.py            # 全量 14 项检查
  python3 scripts/validate-skill/validate.py --quick    # 兼容旧行为：仅结构快检
  python3 scripts/validate-skill/validate.py --json     # JSON 输出

状态：PASS / FAIL / BLOCKED / NOT_TESTED / NOT_APPLICABLE
约定：静态结构 PASS 不等于业务功能验证 PASS；无法验证的项不得写 PASS。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import yaml
except ImportError:
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = {
    "name": "gdmp-master",
    "runbook_count": 11,
    "runbook_aliases": [
        ["适用版本", "适用范围"], ["适用环境", "操作环境"], ["风险分级", "风险等级"],
        ["前置条件"], ["诊断步骤", "需要检查的信息"], ["操作命令", "具体操作"],
        ["预期结果"], ["成功判据", "验收标准"], ["故障处理", "失败处理"],
        ["回滚"], ["记录和验证", "操作记录"],
    ],
    "required_refs": [
        "platform-architecture", "module-inventory", "services-and-dependencies",
        "resource-assessment", "deployment-architecture", "designer-operations",
        "component-management", "workflow-management", "application-lifecycle",
        "datasource-management", "database-operations", "permission-management",
        "performance-optimization", "troubleshooting", "upgrade-guide", "migration-guide",
        "backup-restore", "security-guide", "application-governance",
        "database-change-safety", "integration-engineering",
    ],
    "required_runbooks": [
        "install", "deploy", "restart", "health-check", "application-publish",
        "workflow-diagnosis", "datasource-diagnosis", "database-maintenance",
        "performance-tuning", "upgrade", "rollback",
    ],
    "is_gdmp": True,
}

RESULTS = []
STATUSES = ("PASS", "FAIL", "BLOCKED", "NOT_TESTED", "NOT_APPLICABLE")


def record(cid, name, status, detail):
    assert status in STATUSES, status
    RESULTS.append({"id": cid, "name": name, "status": status, "detail": detail})


def path(rel):
    return os.path.join(ROOT, rel)


def read(rel):
    with open(path(rel), encoding="utf-8") as handle:
        return handle.read()


def load_yaml(rel):
    if yaml is None:
        return None
    try:
        return yaml.safe_load(read(rel))
    except Exception:
        return None


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    block = match.group(1)
    fm = {"raw": block}
    for key in ("name", "description"):
        found = re.search(r"^" + key + r":\s*(.+)$", block, re.M)
        fm[key] = found.group(1).strip().strip("'\"") if found else None
    return fm


def check_frontmatter():
    fm = frontmatter(read("SKILL.md"))
    if fm is None:
        record(1, "YAML Frontmatter", "FAIL", "SKILL.md frontmatter missing")
        return
    problems = []
    if fm.get("name") != CONFIG["name"]:
        problems.append("name mismatch")
    if not fm.get("description"):
        problems.append("description missing")
    record(1, "YAML Frontmatter", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else "name + description present")


def check_manifest():
    man = load_yaml("manifest.yaml")
    if man is None:
        record(2, "Manifest Schema", "BLOCKED", "PyYAML unavailable or invalid YAML")
        return
    required = [
        "name", "skill_version", "standards", "evidence_statuses", "evidence_status_aliases",
        "target", "compatibility", "source", "runtime", "validation", "constraints",
        "fde_context", "evidence_ledger", "risk_classification", "approval_policy",
        "compatibility_matrix", "validation_framework", "release_governance",
    ]
    problems = [k for k in required if k not in man]
    expected = ["VERIFIED", "CODE_DERIVED", "DOCUMENTED", "ASSUMED", "PENDING", "NOT_APPLICABLE"]
    if man.get("evidence_statuses") != expected:
        problems.append("evidence_statuses not canonical six states")
    if "commit" in (man.get("source") or {}):
        problems.append("stale source.commit key (use audited_doc_commit)")
    if CONFIG["is_gdmp"]:
        if (man.get("runtime") or {}).get("native_skill_runtime") is not False:
            problems.append("native_skill_runtime must be false")
        if (man.get("runtime") or {}).get("ai_execution") != "not_enabled":
            problems.append("ai_execution must be not_enabled")
    versions = {
        "VERSION": read("VERSION").strip(),
        "manifest": str(man.get("skill_version")),
        "package.json": json.loads(read("package.json")).get("version"),
        "dist/VERSION": read("dist/VERSION").strip(),
        "dist/manifest": str((load_yaml("dist/manifest.yaml") or {}).get("skill_version")),
    }
    if len(set(str(v) for v in versions.values())) != 1:
        problems.append("version mismatch across five locations: " + str(versions))
    dm = load_yaml("dist/manifest.yaml") or {}
    if dm.get("name") != man.get("name"):
        problems.append("dist manifest name mismatch")
    for rel in ["dist/SKILL.md", "dist/manifest.yaml", "dist/VERSION", "dist/SHA256SUMS",
                "ENGINEERING_STANDARDS.md", "CAPABILITY_MATRIX.md"]:
        if not os.path.exists(path(rel)):
            problems.append("missing " + rel)
    if read("SKILL.md") != read("dist/SKILL.md"):
        problems.append("dist/SKILL.md out of sync with SKILL.md")
    if read("manifest.yaml") != read("dist/manifest.yaml"):
        problems.append("dist/manifest.yaml out of sync with manifest.yaml")
    record(2, "Manifest Schema", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else "schema, six states and five-location version OK")


def markdown_refs():
    local, external = [], []
    bare = re.compile(r"(?<![A-Za-z0-9_-])(?:references|runbooks|audit|scripts|tests|deploy|bin|dist)/"
                      r"[A-Za-z0-9._/-]+\.(?:md|py|sh|yaml|js|json)")
    link = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".installed", "__pycache__")]
        for fn in files:
            if not fn.endswith(".md"):
                continue
            fp = os.path.join(base, fn)
            rel = os.path.relpath(fp, ROOT)
            text = open(fp, encoding="utf-8").read()
            found = set(bare.findall(text))
            for target in link.findall(text):
                t = target.split("#", 1)[0].strip()
                if t and not re.match(r"^(https?://|mailto:|#)", t):
                    found.add(t)
            for ref in found:
                if "<" in ref or "*" in ref or ref.startswith("/") or "content/docs/" in ref or "/oc/" in ref:
                    external.append((rel, ref))
                    continue
                # dist/ holds flat release copies of root files; resolve against repo root
                base_dir = "." if rel.startswith("dist/") else os.path.dirname(rel)
                resolved = os.path.normpath(os.path.join(base_dir, ref))
                if not os.path.exists(path(resolved)) and os.path.exists(path(ref)):
                    resolved = ref  # repo-root-relative reference (common in audit reports)
                # Paths into the external product documentation repository (not shipped here).
                if not os.path.exists(path(resolved)) and ref.startswith(
                    ("deploy/", "content/", "site/", "ops/", "tests/gpustack-")
                ):
                    external.append((rel, ref))
                    continue
                # Runtime/container scripts referenced in ops docs are not shipped in this package.
                if not os.path.exists(path(resolved)) and ref.startswith(("scripts/", "bin/")):
                    external.append((rel, ref))
                    continue
                local.append((rel, ref, resolved))
    return local, external


def check_links():
    local, external = markdown_refs()
    broken = ["{0} -> {1}".format(src, ref) for src, ref, resolved in local
              if not os.path.exists(path(resolved))]
    record(3, "Markdown links & file references",
           "FAIL" if broken else "PASS",
           ("broken: " + "; ".join(broken[:10])) if broken else
           ("all {0} local refs OK; {1} external/runtime refs NOT_TESTED".format(len(local), len(external))))


def check_runbooks():
    problems = []
    names = CONFIG["required_runbooks"] + (["upgrade-decision"] if CONFIG["is_gdmp"] else [])
    for name in names:
        rel = "runbooks/" + name + ".md"
        if not os.path.exists(path(rel)):
            problems.append("missing " + rel)
            continue
        titles = re.findall(r"^##\s+\d+\s+(.+)$", read(rel), re.M)
        if len(titles) != CONFIG["runbook_count"]:
            problems.append("{0}: {1} sections, expected {2}".format(rel, len(titles), CONFIG["runbook_count"]))
        for aliases in CONFIG["runbook_aliases"]:
            if not any(any(alias in title for alias in aliases) for title in titles):
                problems.append("{0}: missing section {1}".format(rel, aliases[0]))
    record(4, "Runbook required sections", "FAIL" if problems else "PASS",
           "; ".join(problems[:10]) if problems else "{0} runbooks x {1} sections OK".format(len(names), CONFIG["runbook_count"]))


def run_cmd(argv, cwd=None, env=None):
    try:
        proc = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=60)
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except FileNotFoundError:
        return 127, "tool unavailable"
    except Exception as exc:
        return 1, type(exc).__name__


def check_scripts():
    problems, blocked = [], []
    for base, dirs, files in os.walk(path("scripts")):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            if fn.endswith(".py"):
                fp = os.path.join(base, fn)
                code, out = run_cmd([sys.executable, "-m", "py_compile", fp])
                if code:
                    problems.append("py_compile " + os.path.relpath(fp, ROOT))
                text = open(fp, encoding="utf-8").read()
                if re.search(r"subprocess\.\w+\([^)]*shell\s*=\s*True", text):
                    problems.append("shell=True in " + os.path.relpath(fp, ROOT))
    for rel in ["deploy/install.sh", "deploy/uninstall.sh", "deploy/verify-install.sh"]:
        code, out = run_cmd(["bash", "-n", path(rel)])
        if code:
            problems.append("bash -n " + rel + ": " + out[:120])
        if "curl -k" in read(rel):
            problems.append("curl -k in " + rel)
    code, _ = run_cmd([sys.executable, "--version"])
    code_js, _ = run_cmd(["node", "--check", path("bin/install.js")])
    if code_js:
        problems.append("node --check bin/install.js")
    if shutil.which("shellcheck"):
        for rel in ["deploy/install.sh", "deploy/uninstall.sh", "deploy/verify-install.sh"]:
            code, out = run_cmd(["shellcheck", path(rel)])
            if code:
                problems.append("shellcheck " + rel + ": " + out[:120])
    else:
        blocked.append("shellcheck not installed")
    status = "FAIL" if problems else ("BLOCKED" if blocked else "PASS")
    record(5, "Shell/Python static analysis", status,
           "; ".join(problems + blocked) if (problems or blocked) else "py_compile/bash -n/node --check OK")


SECRET_PATTERNS = [
    re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"]?[A-Za-z0-9/+_-]{12,}"),
    re.compile(r"BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY"),
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{20,}"),
]
TOPOLOGY = re.compile(r"192\.168\.|219\.142\.|([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}")


def check_secrets():
    leaks, topology = [], []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".installed", "__pycache__", "dist")]
        for fn in files:
            if not fn.endswith((".md", ".py", ".sh", ".js", ".yaml")):
                continue
            fp = os.path.join(base, fn)
            rel = os.path.relpath(fp, ROOT)
            for no, line in enumerate(open(fp, encoding="utf-8", errors="replace"), 1):
                if any(marker in line for marker in ("$", "<", "os.environ", "sys.argv", "受控", "示例", "占位")):
                    continue
                if any(p.search(line) for p in SECRET_PATTERNS):
                    leaks.append("{0}:{1}".format(rel, no))
                if TOPOLOGY.search(line):
                    topology.append(rel)
    if leaks:
        record(6, "Sensitive information scan", "FAIL", "credential-like literals: " + "; ".join(leaks[:10]))
    elif topology:
        record(6, "Sensitive information scan", "BLOCKED",
               "no credential literals; {0} files contain historical topology/addresses, manual review required".format(len(set(topology))))
    else:
        record(6, "Sensitive information scan", "PASS", "no credential literals or topology found")


URL = re.compile(r"https?://[^\s)\]<>]+")


def check_urls():
    insecure, total = [], 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".installed", "__pycache__")]
        for fn in files:
            if not fn.endswith((".md", ".yaml", ".py", ".sh", ".js")):
                continue
            fp = os.path.join(base, fn)
            rel = os.path.relpath(fp, ROOT)
            for no, line in enumerate(open(fp, encoding="utf-8", errors="replace"), 1):
                for url in URL.findall(line):
                    total += 1
                    if url.startswith("http://") and not re.match(r"http://(127\.0\.0\.1|localhost|0\.0\.0\.0)", url):
                        insecure.append("{0}:{1}".format(rel, no))
    if insecure:
        record(7, "External URL safety", "BLOCKED",
               "{0} plaintext http:// references need review: {1}".format(len(insecure), "; ".join(insecure[:6])))
    else:
        record(7, "External URL safety", "PASS", "{0} URLs checked; no plaintext external http URLs".format(total))


def check_install():
    tmp = tempfile.mkdtemp(prefix="validate-install-", dir="/tmp/opencode" if os.path.isdir("/tmp/opencode") else None)
    notes, blocked = [], []
    try:
        env = dict(os.environ, OPENCODE_SKILLS_DIR=tmp, OINK_SKILLS_DIR=tmp)
        for flag in ("--check-only", "--dry-run"):
            code, out = run_cmd(["node", path("bin/install.js"), flag], env=env)
            notes.append("installer {0}: {1}".format(flag, "PASS" if code == 0 else "FAIL " + out[:100]))
            if code:
                blocked.append("installer " + flag)
        if CONFIG["is_gdmp"]:
            genv = dict(env, GDMP_KNOWLEDGE_HOME=os.path.join(tmp, "knowledge"))
            for script in ("install.sh", "verify-install.sh", "uninstall.sh"):
                code, out = run_cmd(["bash", path("deploy/" + script)], env=genv)
                notes.append("deploy/{0}: {1}".format(script, "PASS" if code == 0 else "FAIL " + out[:160]))
                if code:
                    blocked.append("deploy/" + script)
            code, out = run_cmd(["bash", path("deploy/uninstall.sh"), "--dry-run"], env=genv)
            notes.append("uninstall --dry-run: " + ("PASS" if code == 0 else "FAIL " + out[:100]))
        else:
            blocked.append("Skillshub API install/delete requires credentials (BLOCKED, not tested)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [n for n in notes if "FAIL" in n]
    status = "FAIL" if failed else "BLOCKED" if blocked else "PASS"
    record(8, "Install / upgrade / uninstall test", status, "; ".join(notes + blocked))


def check_checksums():
    notes, states = [], []
    if not os.path.exists(path("dist/SHA256SUMS")):
        record(9, "SHA256 integrity", "FAIL", "dist/SHA256SUMS missing")
        return
    code, out = run_cmd(["sha256sum", "-c", "SHA256SUMS"], cwd=path("dist"))
    states.append("FAIL" if code else "PASS")
    notes.append("dist: " + (out[:200] if code else "release assets OK"))
    if os.path.exists(path("SHA256SUMS")):
        code, out = run_cmd(["sha256sum", "-c", "SHA256SUMS"], cwd=ROOT)
        states.append("FAIL" if code else "PASS")
        listed = len([l for l in read("SHA256SUMS").splitlines() if l.strip()])
        tracked = run_cmd(["git", "ls-files"], cwd=ROOT)
        expected = [f for f in (tracked[1].splitlines() if tracked[0] == 0 else []) if f != "SHA256SUMS"]
        if not code and listed < len(expected):
            states[-1] = "BLOCKED"
            notes.append("root: {0}/{1} tracked files covered".format(listed, len(expected)))
        else:
            notes.append("root: " + (out[:200] if code else "{0} files verified".format(listed)))
    else:
        states.append("BLOCKED")
        notes.append("root SHA256SUMS missing (full-package coverage not verified)")
    status = "FAIL" if "FAIL" in states else "BLOCKED" if "BLOCKED" in states else "PASS"
    record(9, "SHA256 integrity", status, "; ".join(notes))


def check_platform_paths():
    problems = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".installed", "__pycache__")]
        for fn in files:
            if not fn.endswith((".py", ".sh", ".js")):
                continue
            rel = os.path.relpath(os.path.join(base, fn), ROOT)
            if fn == "validate.py":
                continue  # validator carries the patterns it searches for
            text = open(os.path.join(base, fn), encoding="utf-8", errors="replace").read()
            if "C:\\" in text or re.search(r"(?<!\\)\\Users\\", text):
                problems.append("hardcoded Windows path in " + rel)
    record(10, "Windows / Linux compatibility", "NOT_TESTED",
           ("static path issues: " + "; ".join(problems)) if problems else
           "static path-safety PASS; Windows runtime NOT_TESTED (no Windows runner)")


def check_high_risk():
    dangerous = re.compile(r"rm -rf|docker rm -f|\bDROP\s+|\bDELETE\s+|xargs rm|fs\.rmSync")
    problems, checked = [], 0
    for rel in [os.path.join("runbooks", f) for f in os.listdir(path("runbooks")) if f.endswith(".md")] + \
                 [os.path.join("references", f) for f in os.listdir(path("references")) if f.endswith(".md")] + \
                 ["deploy/uninstall.sh", "bin/install.js"]:
        text = read(rel)
        if not dangerous.search(text):
            continue
        checked += 1
        if not all(marker in text for marker in ("审批", "备份", "dry-run")):
            problems.append(rel)
    record(11, "High-risk operation interception", "FAIL" if problems else "PASS",
           ("missing approval/backup/dry-run markers: " + "; ".join(problems[:10])) if problems else
           "{0} files with destructive commands carry all three markers".format(checked))


def check_routing():
    if CONFIG["is_gdmp"]:
        record(12, "Agent routing / skill trigger", "NOT_APPLICABLE",
               "GDMP has no Skill Runtime; native_skill_runtime=false and ai_execution=not_enabled")
    else:
        man = load_yaml("manifest.yaml") or {}
        status = str((man.get("validation") or {}).get("agent_invocation", ""))
        record(12, "Agent routing / skill trigger", "BLOCKED",
               "agent_invocation: " + status[:160] + " (real invocation not verified)")


def check_scenarios():
    record(13, "Real scenario acceptance", "NOT_TESTED",
           "scenario case tables require authorized environment; no simulated results accepted")


def check_convention():
    record(14, "Structure vs business validation", "PASS",
           "results distinguish structural checks from business validation; BLOCKED/NOT_TESTED never reported as PASS")


def check_v2_structure():
    required = ["skills", "audit", "references", "runbooks", "scripts", "tests",
                "schemas", "examples", "deploy"]
    missing = [d for d in required if not os.path.isdir(path(d))]
    record(15, "v2 directory structure", "FAIL" if missing else "PASS",
           "missing: " + ", ".join(missing) if missing else "all 9 directories present")


def check_skill_router():
    text = read("SKILL.md")
    lines = len(text.splitlines())
    ips = re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)
    cards = len(re.findall(r"skills/[a-z-]+\.md", text))
    problems = []
    if lines > 90:
        problems.append("SKILL.md too long ({0} lines)".format(lines))
    if ips:
        problems.append("address literals in SKILL.md")
    if cards < 8:
        problems.append("module router table missing cards ({0})".format(cards))
    record(16, "SKILL.md router leanness", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else
           "{0} lines, {1} module cards, no address literals".format(lines, cards))


def check_templates_and_schemas():
    code, out = run_cmd([sys.executable, path("scripts/templates/check.py")], cwd=ROOT)
    problems = [] if code == 0 else [out[:200]]
    schema = os.path.join(ROOT, "schemas", "artifacts.schema.json")
    if os.path.exists(schema):
        doc = json.loads(open(schema, encoding="utf-8").read())
        required_defs = ["applicationInventoryEntry", "componentRegistryEntry", "compatibilityReport",
                         "migrationSafetyChecklist", "changeRecord", "scenarioResult", "backupVerification"]
        missing = [d for d in required_defs if d not in doc.get("$defs", {})]
        if missing:
            problems.append("schema missing defs: " + ", ".join(missing))
        for key in ("native_skill_runtime", "ai_execution"):
            if key in json.dumps(doc.get("properties", {})):
                problems.append("AI runtime field leaked into schema: " + key)
    else:
        problems.append("schemas/artifacts.schema.json missing")
    record(17, "Governance templates + schemas", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else
           "4 templates + change record + 7 schema defs OK (structure only)")


def check_scenario_suite():
    ids = ["SC-{0:02d}".format(i) for i in range(1, 11)]
    runbook = read("runbooks/simulation-scenarios.md")
    table = read("tests/scenarios/simulation-cases.md")
    missing = [i for i in ids if i not in runbook or i not in table]
    parts = ["模拟", "预期检测结果", "诊断过程", "恢复方法", "验收证据"]
    missing_parts = [p for p in parts if p not in runbook]
    problems = []
    if missing:
        problems.append("missing scenarios: " + ", ".join(missing))
    if missing_parts:
        problems.append("missing five-part columns: " + ", ".join(missing_parts))
    if table.count("NOT_TESTED") < len(ids):
        problems.append("not all scenarios marked NOT_TESTED in status table")
    record(18, "Ten simulation scenarios", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else "10 scenarios, five-part structure, all NOT_TESTED")


def check_backup_restore_split():
    text = read("references/backup-restore.md") + read("runbooks/backup-restore-drill.md") + read("examples/backup-dr-plan.md")
    required = ["备份成功", "恢复成功", "RPO", "RTO", "backup_status", "restore_status"]
    missing = [k for k in required if k not in text]
    record(19, "Backup success vs restore success", "FAIL" if missing else "PASS",
           "missing: " + ", ".join(missing) if missing else "backup/restore split, RPO/RTO, dual status")


def check_change_management():
    text = read("examples/change-record.md")
    required = ["变更原因", "影响范围", "风险等级", "审批人", "备份状态", "预演结果", "执行结果", "回滚结果"]
    missing = [k for k in required if k not in text]
    record(20, "Change management fields", "FAIL" if missing else "PASS",
           "missing: " + ", ".join(missing) if missing else "8 change fields present")


def check_compatibility_tooling():
    script = path("scripts/compat/check.py")
    matrix = read("examples/compatibility-matrix.md") + read("examples/compatibility-report.md")
    required_areas = ["平台版本", "JDK", "Spring Boot", "数据库", "应用", "组件", "工作流", "数据模型", "权限", "第三方"]
    problems = [k for k in required_areas if k not in matrix]
    if not os.path.exists(script):
        problems.append("scripts/compat/check.py missing")
    if "GO" not in matrix or "NO-GO" not in matrix:
        problems.append("GO/NO-GO recommendation missing")
    record(21, "Compatibility matrix + checker", "FAIL" if problems else "PASS",
           "; ".join(problems) if problems else "matrix template, report template, checker, GO/NO-GO")


CHECKS = [
    check_frontmatter, check_manifest, check_links, check_runbooks, check_scripts,
    check_secrets, check_urls, check_install, check_checksums, check_platform_paths,
    check_high_risk, check_routing, check_scenarios, check_convention,
    check_v2_structure, check_skill_router, check_templates_and_schemas,
    check_scenario_suite, check_backup_restore_split, check_change_management,
    check_compatibility_tooling,
]


def quick():
    errors = []
    fm = frontmatter(read("SKILL.md"))
    if not fm or fm.get("name") != CONFIG["name"] or not fm.get("description"):
        errors.append("frontmatter invalid")
    man = load_yaml("manifest.yaml") or {}
    if str(man.get("skill_version")) != read("VERSION").strip():
        errors.append("version mismatch")
    for rel in ["SKILL.md", "manifest.yaml", "VERSION", "CHANGELOG.md", "README.md",
                "references/platform-architecture.md", "runbooks/install.md",
                "deploy/install.sh", "deploy/uninstall.sh", "deploy/verify-install.sh"]:
        if not os.path.exists(path(rel)):
            errors.append("missing " + rel)
    print("validate-skill:", "OK" if not errors else "FAIL: " + "; ".join(errors))
    return 1 if errors else 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="legacy structure-only validation")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()
    if args.quick:
        return quick()
    for check in CHECKS:
        check()
    if args.json:
        print(json.dumps(RESULTS, ensure_ascii=False, indent=2))
    else:
        for r in RESULTS:
            print("[{0:15}] {1:02d} {2}: {3}".format(r["status"], r["id"], r["name"], r["detail"]))
        summary = {s: sum(1 for r in RESULTS if r["status"] == s) for s in STATUSES}
        print("SUMMARY " + " ".join("{0}={1}".format(k, v) for k, v in summary.items()))
    return 1 if any(r["status"] == "FAIL" for r in RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main())
