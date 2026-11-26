import { spawnSync } from "node:child_process";
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, rmSync, symlinkSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

export const repoRoot = join(dirname(fileURLToPath(import.meta.url)), "..");

const tempDirs = new Set();
const links = new Set();

// Temp dirs are removed when the test process exits, because tests read the home after runGenerate returns.
export function track(dir) {
  tempDirs.add(dir);
}

export function cleanup() {
  // Unlink the node_modules junction first so the recursive delete never follows it into the repo.
  for (const link of links) {
    try {
      if (lstatSync(link).isSymbolicLink()) {
        unlinkSync(link);
      }
    } catch {}
  }
  links.clear();
  for (const dir of tempDirs) {
    rmSync(dir, { recursive: true, force: true });
  }
  tempDirs.clear();
}

process.on("exit", cleanup);

function listFiles(dir) {
  return readdirSync(dir, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => relative(dir, join(entry.parentPath, entry.name)).split("\\").join("/"))
    .sort();
}

export async function runGenerate({ script = "generate", extraFiles = {}, home, work } = {}) {
  const base = mkdtempSync(join(tmpdir(), "gda-"));
  track(base);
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
    links.add(join(work, "node_modules"));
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
    env: { ...process.env, HOME: home, HOME_DIR: home, USERPROFILE: home, CODEX_HOME: join(home, ".codex") },
  });
  if (result.status !== 0) {
    throw new Error(`npm run ${script} failed (${result.status})\n${result.stdout}\n${result.stderr}`);
  }
  return { home, work, files: listFiles(home) };
}
