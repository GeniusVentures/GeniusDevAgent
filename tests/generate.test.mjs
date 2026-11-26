import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { runGenerate, track } from "./helpers.mjs";

const SKILLS = ["architecture-review", "gnus-standup"];
// Claude reads .claude/skills; Codex, Copilot and Cursor read .agents/skills. See docs/tool-paths.md.
const SKILL_ROOTS = [".claude/skills", ".agents/skills"];
const UNWRITTEN_SKILL_ROOTS = [".copilot/skills", ".cursor/skills", ".codex/skills"];

const hashAll = (home, files) =>
  Object.fromEntries(files.map((f) => [f, createHash("sha256").update(readFileSync(join(home, f))).digest("hex")]));

test("skills land in the folders the tools read", async () => {
  const { files } = await runGenerate();
  for (const root of SKILL_ROOTS) {
    for (const skill of SKILLS) {
      assert.ok(files.includes(`${root}/${skill}/SKILL.md`), `missing ${root}/${skill}/SKILL.md`);
    }
  }
});

test("skills are not written into folders another tool already supplies", async () => {
  const { files } = await runGenerate();
  const extra = files.filter((f) => UNWRITTEN_SKILL_ROOTS.some((r) => f.startsWith(`${r}/`)));
  assert.deepEqual(extra, []);
});

test("no rules at user level", async () => {
  const { files } = await runGenerate();
  const banned = files.filter(
    (f) =>
      ["CLAUDE.md", "AGENTS.md", "copilot-instructions.md"].includes(f.split("/").pop()) ||
      f.startsWith(".claude/rules/") ||
      f.startsWith(".copilot/instructions/"),
  );
  assert.deepEqual(banned, []);
});

test("output is LF", async () => {
  const { home, files } = await runGenerate();
  assert.ok(files.length > 0);
  const crlf = files.filter((f) => readFileSync(join(home, f), "utf8").includes("\r\n"));
  assert.deepEqual(crlf, []);
});

test("generate is idempotent", async () => {
  const first = await runGenerate();
  const before = hashAll(first.home, first.files);
  const second = await runGenerate({ home: first.home, work: first.work });
  assert.deepEqual(hashAll(second.home, second.files), before);
});

test("GSM skills absent by default", async () => {
  const { files } = await runGenerate();
  assert.deepEqual(files.filter((f) => f.includes("history-export")), []);
});

test("generate:gsm adds history-export to the same folders", async () => {
  const { files } = await runGenerate({ script: "generate:gsm" });
  for (const root of SKILL_ROOTS) {
    for (const skill of [...SKILLS, "history-export"]) {
      assert.ok(files.includes(`${root}/${skill}/SKILL.md`), `missing ${root}/${skill}/SKILL.md`);
    }
  }
  assert.deepEqual(files.filter((f) => UNWRITTEN_SKILL_ROOTS.some((r) => f.startsWith(`${r}/`))), []);
});

const BODY = "Review carefully.\n\nKeep \\d and ''' and \"\"\" intact.\n";
const AGENT = `---
name: reviewer
description: Reviews diffs
claudecode:
  model: opus
  tools: ["Read", "Grep"]
---
${BODY}`;

const generateWithAgent = () => runGenerate({ extraFiles: { "subagents/reviewer.md": AGENT } });

test("claude agent keeps model and tools", async () => {
  const { home } = await generateWithAgent();
  const front = readFileSync(join(home, ".claude/agents/reviewer.md"), "utf8").split("---")[1];
  assert.match(front, /^model: opus$/m);
  assert.match(front, /Read/);
  assert.match(front, /Grep/);
});

// Decodes a TOML string value (basic, literal, and their multi-line forms) without a parser dependency.
function tomlString(text, key) {
  const m = text.match(new RegExp(`^${key} = ("""|'''|"|')`, "m"));
  assert.ok(m, `no ${key} key`);
  const quote = m[1];
  const literal = quote[0] === "'";
  let i = m.index + m[0].length;
  if (quote.length === 3 && text[i] === "\n") {
    i += 1;
  }
  let out = "";
  while (i < text.length) {
    if (text.startsWith(quote, i)) {
      return out;
    }
    if (!literal && text[i] === "\\") {
      const c = text[i + 1];
      const escapes = { n: "\n", t: "\t", r: "\r", '"': '"', "\\": "\\" };
      assert.ok(c in escapes, `unhandled escape \\${c}`);
      out += escapes[c];
      i += 2;
    } else {
      out += text[i];
      i += 1;
    }
  }
  return assert.fail(`unterminated ${key}`);
}

test("codex agent is valid TOML", async () => {
  const { home } = await generateWithAgent();
  const text = readFileSync(join(home, ".codex/agents/reviewer.toml"), "utf8");
  assert.equal(tomlString(text, "name"), "reviewer");
  assert.equal(tomlString(text, "description"), "Reviews diffs");
  assert.equal(tomlString(text, "developer_instructions").trim(), BODY.trim());
});

test("copilot agent exists and cursor gets none of its own", async () => {
  const { files } = await generateWithAgent();
  assert.ok(files.includes(".copilot/agents/reviewer.agent.md"));
  assert.deepEqual(files.filter((f) => f.startsWith(".cursor/")), []);
});

// rulesync has no overwrite guard: a same-named skill in a folder we write is replaced.
// Pinned so a rulesync upgrade that changes this is noticed. Files rulesync does not write survive.
test("same-named skill in a written folder is replaced, other files survive", async () => {
  const base = mkdtempSync(join(tmpdir(), "gda-foreign-"));
  track(base);
  const home = join(base, "home");
  const dir = join(home, ".claude/skills/architecture-review");
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "SKILL.md"), "MY OWN SKILL\n");
  writeFileSync(join(dir, "mine.txt"), "MY NOTES\n");
  const { files } = await runGenerate({ home, work: join(base, "work") });
  assert.match(readFileSync(join(dir, "SKILL.md"), "utf8"), /^---\nname: architecture-review/);
  assert.ok(files.includes(".claude/skills/architecture-review/mine.txt"));
});

test("a differently named user skill is left alone", async () => {
  const base = mkdtempSync(join(tmpdir(), "gda-foreign-"));
  const home = join(base, "home");
  track(base);
  const mine = join(home, ".claude/skills/my-own-skill/SKILL.md");
  mkdirSync(join(mine, ".."), { recursive: true });
  writeFileSync(mine, "MINE\n");
  const { files } = await runGenerate({ home, work: join(base, "work") });
  assert.equal(readFileSync(mine, "utf8"), "MINE\n");
  assert.ok(files.includes(".claude/skills/architecture-review/SKILL.md"));
});
