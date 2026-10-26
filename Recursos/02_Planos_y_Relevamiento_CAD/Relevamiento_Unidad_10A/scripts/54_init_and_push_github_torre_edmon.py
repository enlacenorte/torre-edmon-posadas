import os
import subprocess

ROOT = r"c:\Proyecto Antigravity Edmon"

# 1. Find any files > 85 MB so we add them to .gitignore (GitHub has a hard 100 MB file limit)
large_files = []
for root, dirs, files in os.walk(ROOT):
    if ".git" in root or "node_modules" in root or ".venv" in root:
        continue
    for f in files:
        fp = os.path.join(root, f)
        try:
            sz = os.path.getsize(fp)
            if sz > 85 * 1024 * 1024:
                rel = os.path.relpath(fp, ROOT).replace("\\", "/")
                large_files.append((rel, round(sz / (1024*1024), 1)))
        except Exception:
            pass

print("Large files (>85MB) excluded for GitHub limit:", large_files)

gitignore_lines = [
    ".venv/",
    "__pycache__/",
    "node_modules/",
    ".env",
    "*.env",
    "*.tmp",
    "*.bak",
]
for rel, mb in large_files:
    gitignore_lines.append(rel)

with open(os.path.join(ROOT, ".gitignore"), "w", encoding="utf-8") as f:
    f.write("\n".join(gitignore_lines) + "\n")

def run_cmd(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    print("CMD:", " ".join(cmd))
    if r.stdout.strip():
        print("OUT:", r.stdout[:600].strip())
    if r.stderr.strip():
        print("ERR:", r.stderr[:600].strip())
    return r

if not os.path.exists(os.path.join(ROOT, ".git")):
    run_cmd(["git", "init", "-b", "main"])

run_cmd(["git", "add", "."])
run_cmd(["git", "commit", "-m", "feat(v3.4): Canonical Knowledge System, Kimi 3.1 Red-Team Audit (Sections 1-10), CAD Analysis & Plates 01-06"])

# Check if repo enlacenorte/torre-edmon-posadas exists on GitHub, create private if not, and push
r_view = subprocess.run(["gh", "repo", "view", "enlacenorte/torre-edmon-posadas"], cwd=ROOT, capture_output=True, text=True)
if r_view.returncode != 0:
    run_cmd([
        "gh", "repo", "create", "enlacenorte/torre-edmon-posadas",
        "--private",
        "--description", "Proyecto Torre Edmon (Fideicomiso Costa Posadas) - Sistema Maestro de Conocimiento V3.4, Relevamiento CAD, Auditoria Red-Team Kimi 3.1 y Laminas Tecnicas",
        "--source=.",
        "--remote=origin",
        "--push"
    ])
else:
    run_cmd(["git", "remote", "add", "origin", "https://github.com/enlacenorte/torre-edmon-posadas.git"])
    run_cmd(["git", "push", "-u", "origin", "main"])
