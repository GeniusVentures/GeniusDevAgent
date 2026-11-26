import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

export const repoRoot = join(dirname(fileURLToPath(import.meta.url)), "..");

function listFiles(dir) {
  return readdirSync(dir, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => relative(dir, join(entry.parentPath, entry.name)).split("\\").join("/"))
    .sort();
}

export async function runGenerate({ script = "generate", extraFiles = {}, home, work } = {}) {
  const base = mkdtempSync(join(tmpdir(), "gda-"));
  work ??= join(base, "work");
  home ??= join(base, "home");
  mkdirSync(work, { recursive: true });
  mkdirSync(home, { recursive: true });

  if (!existsSync(join(work, ".rulesync"))) {
    cpSync(join(repoRoot, ".rulesync"), join(work, ".rulesync"), { recursive: true });
    for (const name of ["rulesync.jsonc", "package.json"]) {
      cpSync(join(repoRoot, name), join(work, name));
    }
    if (existsSync(join(repoRoot, ".rulesync-gsm"))) {
      cpSync(join(repoRoot, ".rulesync-gsm"), join(work, ".rulesync-gsm"), { recursive: true });
    }
    symlinkSync(join(repoRoot, "node_modules"), join(work, "node_modules"), "junction");
  }
  for (const [path, content] of Object.entries(extraFiles)) {
    const target = join(work, ".rulesync", path);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, content);
  }

  const result = spawnSync(`npm run ${script}`, {
    cwd: work,
    shell: true,
    encoding: "utf8",
    env: { ...process.env, HOME: home, USERPROFILE: home, CODEX_HOME: join(home, ".codex") },
  });
  if (result.status !== 0) {
    throw new Error(`npm run ${script} failed (${result.status})\n${result.stdout}\n${result.stderr}`);
  }
  return { home, work, files: listFiles(home) };
}
