#!/usr/bin/env python3
"""PostgreSQL 健康检查清单与只读探测模板生成器。

不连接数据库、不要求或读取凭据、不修改任何数据；输出检查项、只读 SQL 模板与 PENDING 状态。
真实采集需授权后由现场 DBA 在受控环境执行（不绕过任何权限）。
"""
import datetime
import json
import shutil
import sys

CHECKS = [
    ("connectivity", "SELECT 1;", "是否可连接"),
    ("version", "SHOW server_version;", "PostgreSQL 版本（基线 16.16）"),
    ("connections", "SELECT count(*) FROM pg_stat_activity;", "连接数与 max_connections"),
    ("druid_pool", None, "Druid active/idle/waiting + get connection timeout"),
    ("idle_in_transaction", "SELECT count(*) FROM pg_stat_activity WHERE state='idle in transaction';", "空闲长事务"),
    ("long_transactions", "SELECT pid, xact_start FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start;",
     "长事务"),
    ("lock_waits", "SELECT locktype, mode, granted, pid FROM pg_locks WHERE NOT granted;", "锁等待"),
    ("slow_query", "-- top N slow queries from pg_stat_statements if enabled", "慢查询与 EXPLAIN"),
    ("index", "SELECT schemaname, tablename, indexname FROM pg_indexes;", "索引清单与有效性"),
    ("table_size", "SELECT relname, pg_total_relation_size(oid) FROM pg_class ORDER BY 2 DESC LIMIT 20;", "表体积"),
    ("disk", None, "卷/磁盘使用率、inode、WAL 增长"),
    ("backup", None, "最近备份时间与可校验性（非恢复验证）"),
    ("migration", None, "GdmpTableMigrate 启动日志；无 relation already exists"),
]


def main():
    output = {
        "collected_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "database": "PostgreSQL 16.16 (documented baseline; runtime PENDING)",
        "checks": [{"area": name, "sql_template": sql, "description": desc, "status": "NOT_TESTED"}
                   for name, sql, desc in CHECKS],
        "tools_on_this_host": {"psql": bool(shutil.which("psql")), "pg_dump": bool(shutil.which("pg_dump"))},
        "note": "read-only templates; no credentials; no DB connection; NOT_TESTED until authorized",
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
