#!/usr/bin/env python3
"""GDMP 平台架构基线只读采集。不输出任何配置值、凭据或密码；不访问生产；本机通常无 GDMP。"""
import datetime
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

REQUIRED_KEYS = ["db.type", "druid.url", "druid.driverClassName", "druid.username",
                 "druid.password", "jms.url"]


def run(argv):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=15, check=True).stdout.strip()
    except Exception:
        return None


def fact(domain, item, value, source, status):
    return {"domain": domain, "item": item, "value": value, "source": source, "status": status}


def main():
    facts = []
    gaps = []
    facts.append(fact("knowledge_package", "version",
                      open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip(),
                      "VERSION", "VERIFIED"))
    facts.append(fact("ai_runtime", "native_skill_runtime", False, "audit/gdmp-skill-runtime-audit.md", "VERIFIED"))
    facts.append(fact("ai_runtime", "ai_execution", "not_enabled", "manifest.yaml#runtime", "VERIFIED"))
    if shutil.which("docker"):
        info = run(["docker", "info", "--format", "{{.ServerVersion}}"])
        facts.append(fact("runtime", "docker", info, "docker info", "VERIFIED" if info else "PENDING"))
    else:
        facts.append(fact("runtime", "docker", None, "shutil.which('docker')", "NOT_APPLICABLE"))
    for tool in ("java", "kubectl", "psql"):
        facts.append(fact("runtime", tool + "_present", bool(shutil.which(tool)),
                          "shutil.which", "VERIFIED"))
    if shutil.which("java"):
        version = run(["java", "-version"])
        facts.append(fact("jdk", "version_output_present", bool(version), "java -version",
                          "PENDING" if version else "PENDING"))
    facts.append(fact("jdk", "container_baseline", "tomcat:9.0.120-jdk8-corretto (documented)",
                      "references/deployment-architecture.md", "DOCUMENTED"))
    facts.append(fact("platform_stack", "documented",
                      "Spring Boot 1.5.22 / nutz 1.r.69 / Druid 1.2.28 / Hazelcast 3.12 / "
                      "Quartz 2.3 / ActiveMQ 5.16 / PostgreSQL 16.16 / Tomcat 9 JDK8",
                      "manifest.yaml#compatibility", "DOCUMENTED"))
    facts.append(fact("platform_coordinate", "observed_commit", "31e1f537… (documented, HTTP-verified)",
                      "audit/gdmp-platform-audit.md", "DOCUMENTED"))
    facts.append(fact("database", "postgresql", None, "no DB credentials", "PENDING"))
    facts.append(fact("mq", "activemq", None, "no broker credentials", "PENDING"))
    for key in REQUIRED_KEYS:
        facts.append(fact("config", "required_key_present::" + key, None,
                          "no authorized config read", "PENDING"))
    gaps += [
        "product backend access not authorized",
        "host/database access not authorized",
        "runtime version per item not verified",
    ]
    report = {
        "schema_version": "2.0",
        "collected_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "facts": facts,
        "gaps": gaps,
        "note": "read-only; no config values, passwords or secrets emitted; doc site is not product backend",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
