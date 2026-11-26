import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { runGenerate } from "./helpers.mjs";

const SKILLS = ["architecture-review", "gnus-standup"];
const SKILL_ROOTS = [".claude/skills", ".agents/skills", ".copilot/skills", ".cursor/skills"];

const hashAll = (home, files) =>
  Object.fromEntries(files.map((f) => [f, createHash("sha256").update(readFileSync(join(home, f))).digest("hex")]));

test("skills land in every tool folder", async () => {
  const { files } = await runGenerate();
  for (const root of SKILL_ROOTS) {
    for (const skill of SKILLS) {
      assert.ok(files.includes(`${root}/${skill}/SKILL.md`), `missing ${root}/${skill}/SKILL.md`);
    }
  }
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

test("generate:gsm adds history-export to every tool folder", async () => {
  const { files } = await runGenerate({ script: "generate:gsm" });
  for (const root of SKILL_ROOTS) {
    for (const skill of [...SKILLS, "history-export"]) {
      assert.ok(files.includes(`${root}/${skill}/SKILL.md`), `missing ${root}/${skill}/SKILL.md`);
    }
  }
});
