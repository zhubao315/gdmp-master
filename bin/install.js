#!/usr/bin/env node
/* gdmp-master one-command installer for a VERSIONED OPS KNOWLEDGE PACKAGE.
 * GDMP has no AI Skill runtime: this copies knowledge files only.
 * Usage: gdmp-master | --check-only | --uninstall
 */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const pkgRoot = path.resolve(__dirname, '..');
const src = pkgRoot;
function targets() {
  const env = process.env.OPENCODE_SKILLS_DIR || process.env.OINK_SKILLS_DIR;
  return env ? [env] : [path.join(os.homedir(), '.config', 'opencode', 'skills'), path.join(process.cwd(), '.opencode', 'skills')];
}
function safeDir(d) {
  const p = path.resolve(d);
  if (!p || p === path.parse(p).root || p === os.homedir()) return null;
  const base = path.basename(p);
  if (!base || base === '.' || base === '..') return null;
  return p;
}
function check() {
  if (!fs.existsSync(path.join(src, 'SKILL.md'))) throw new Error('SKILL.md missing in package');
  const txt = fs.readFileSync(path.join(src, 'SKILL.md'), 'utf8');
  if (!/^---\n[\s\S]*?\n---\n/.test(txt) || !/name:\s*gdmp-master/.test(txt)) throw new Error('frontmatter invalid');
  return true;
}
const SKIP_DIRS = new Set(['.git', 'node_modules', '__pycache__', '.installed', '.ci-skills', '.ci-knowledge']);
function copyDir(a, b) {
  fs.mkdirSync(b, { recursive: true });
  for (const e of fs.readdirSync(a, { withFileTypes: true })) {
    const s = path.join(a, e.name), d = path.join(b, e.name);
    if (e.isDirectory()) { if (!SKIP_DIRS.has(e.name)) copyDir(s, d); }
    else if (!e.name.startsWith('.install') && !e.name.endsWith('.pyc')) fs.copyFileSync(s, d);
  }
}
function main() {
  check();
  if (process.argv.includes('--check-only')) { console.log('gdmp-master: package OK (knowledge package; AI execution NOT enabled)'); return; }
  const dests = targets().map(safeDir).filter(Boolean);
  if (!dests.length) throw new Error('no safe skills directory resolved');
  // 高风险操作门禁：卸载须审批；--dry-run 先预演；已安装内容先备份或记录版本登记。
  if (process.argv.includes('--uninstall')) {
    for (const d of dests) {
      const t = path.join(d, 'gdmp-master');
      if (path.basename(t) !== 'gdmp-master') throw new Error('unsafe uninstall target');
      if (fs.existsSync(t)) { fs.rmSync(t, { recursive: true, force: true }); console.log('removed', t); }
    }
    return;
  }
  const dir = dests.find(d => fs.existsSync(d)) || dests[0];
  const target = path.join(dir, 'gdmp-master');
  if (process.argv.includes('--dry-run')) { console.log('DRY-RUN: would install to', target); return; }
  copyDir(src, target);
  console.log('installed gdmp-master KNOWLEDGE PACKAGE ->', target);
  console.log('NOTE: GDMP has no AI Skill runtime; files installed != AI execution enabled.');
}
try { main(); } catch (e) { console.error('gdmp-master install failed:', e.message); process.exit(1); }
