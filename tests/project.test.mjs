import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, unlinkSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, renameSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import { pathToFileURL } from "node:url";
import { test } from "node:test";
import { repoRoot } from "./helpers.mjs";

function listFiles(dir) {
  return readdirSync(dir, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => relative(dir, join(entry.parentPath, entry.name)).split("\\").join("/"))
    .sort();
}

function sh(cmd, cwd, home) {
  const result = spawnSync(cmd, {
    cwd,
    shell: true,
    encoding: "utf8",
    env: { ...process.env, HOME: home, HOME_DIR: home, USERPROFILE: home, CODEX_HOME: join(home, ".codex") },
  });
  assert.equal(result.status, 0, `${cmd} failed\n${result.stdout}\n${result.stderr}`);
}

test("adopting the shared rules keeps the project's own text", () => {
  const base = mkdtempSync(join(tmpdir(), "gda-proj-"));
  const home = join(base, "home");
  const src = join(base, "src");
  const proj = join(base, "proj");
  try {
    for (const dir of [home, src, proj]) {
      mkdirSync(dir, { recursive: true });
    }

    mkdirSync(join(src, ".rulesync"));
    cpSync(join(repoRoot, ".rulesync", "rules"), join(src, ".rulesync", "rules"), { recursive: true });
    writeFileSync(join(src, ".gitattributes"), "* text=auto eol=lf\n");
    sh("git init -q -b main && git add -A && git -c user.email=t@example.com -c user.name=t commit -q -m src", src, home);

    const template = readFileSync(join(repoRoot, "templates", "project", "rulesync.jsonc"), "utf8");
    const config = JSON.parse(template);
    assert.equal(config.delete, false);
    assert.deepEqual(config.features, ["rules"]);
    assert.deepEqual(config.sources[0].rules, ["core", "cpp"]);
    config.sources[0].source = pathToFileURL(src).href;
    writeFileSync(join(proj, "rulesync.jsonc"), JSON.stringify(config, null, 2));
    writeFileSync(join(proj, "AGENTS.md"), "# Project\n\nPROJECT-ONLY TEXT\n");
    symlinkSync(join(repoRoot, "node_modules"), join(proj, "node_modules"), "junction");

    sh("npx rulesync import --targets codexcli --features rules", proj, home);
    renameSync(join(proj, ".rulesync", "rules", "overview.md"), join(proj, ".rulesync", "rules", "00-project.md"));
    sh("npx rulesync install", proj, home);
    sh("npx rulesync generate", proj, home);

    assert.match(readFileSync(join(proj, ".rulesync", "rules", "00-project.md"), "utf8"), /PROJECT-ONLY TEXT/);
    const coreText = "You are a lazy senior developer";
    for (const name of ["AGENTS.md", "CLAUDE.md"]) {
      const text = readFileSync(join(proj, name), "utf8");
      assert.ok(text.includes("PROJECT-ONLY TEXT"), `${name} lost the project text`);
      assert.ok(text.includes(coreText), `${name} lacks core.md`);
      assert.ok(text.indexOf("PROJECT-ONLY TEXT") < text.indexOf(coreText), `${name} puts core before project text`);
      assert.ok(!text.includes("\r\n"), `${name} has CRLF`);
    }
    assert.ok(existsSync(join(proj, "rulesync.lock")));
    assert.ok(existsSync(join(proj, ".claude", "rules", "cpp.md")));

    assert.deepEqual(listFiles(home), []);
    assert.ok(!existsSync(join(repoRoot, "rulesync.lock")));
    assert.ok(!existsSync(join(repoRoot, ".rulesync", "rules", ".curated")));
    for (const dir of [".claude/skills", ".agents/skills", ".github/skills", ".claude/agents", ".github/agents"]) {
      assert.ok(!existsSync(join(proj, dir)), `${dir} should not exist in a project`);
    }
  } finally {
    try {
      unlinkSync(join(proj, "node_modules"));
    } catch {}
    rmSync(base, { recursive: true, force: true });
  }
});
