import { describe, it } from "node:test";
import assert from "node:assert/strict";

import { buildVersionMatrix, combineVersionJobs } from "./build_matrix.ts";

describe("buildVersionMatrix", () => {
  it("basic", () => {
    const versions = {
      "1.21": ["foo", "bar", "neoforge"],
      "1.20": ["common", "fabric", "forge"],
    };

    const matrix = buildVersionMatrix("1.2.3", versions);

    assert.equal(matrix.length, 2);

    const names = matrix.map((job) => job.name);
    assert.ok(names.includes("MC 1.20"));
    assert.ok(names.includes("MC 1.21"));

    const job121 = matrix.find((j) => j.name === "MC 1.21");
    assert.ok(job121);
    assert.deepEqual(job121.gradle_args, [":neoforge:1.21:buildAndCollect"]);

    const job120 = matrix.find((j) => j.name === "MC 1.20");
    assert.ok(job120);
    assert.deepEqual(job120.gradle_args, [
      ":fabric:1.20:buildAndCollect",
      ":forge:1.20:buildAndCollect",
    ]);
    assert.equal(job120.upload?.name, "mc-1.20");
  });
});

describe("combineVersionJobs", () => {
  it("builds every Minecraft version in one invocation", () => {
    const versions = {
      "1.21.11": ["common", "fabric"],
      "26.1:26.1.2": ["common", "fabric"],
      "26.2": ["common", "fabric"],
      "26.3": ["common", "fabric"],
      "26.4": ["common", "fabric"],
    };
    const individual = buildVersionMatrix("26.12.0", versions);
    const combined = combineVersionJobs(individual);
    assert.equal(combined.length, 1);
    assert.deepEqual(combined[0]?.gradle_args, [
      ...individual.flatMap((job) => job.gradle_args),
      "--continue",
      "--no-parallel",
      "--max-workers=2",
    ]);
    assert.equal(combined[0]?.upload?.name, "mc-all");
    assert.equal(combined[0]?.upload?.path, "build/libs/26.12.0/*.jar");
    assert.equal(combined[0]?.upload?.archive, true);
  });

  it("does not create an empty build job", () => {
    assert.deepEqual(combineVersionJobs([]), []);
  });

  it("rejects inconsistent artifact directories", () => {
    const a = buildVersionMatrix("26.12.0", { "26.3": ["fabric"] });
    const b = buildVersionMatrix("26.12.1", { "26.4": ["fabric"] });
    assert.throws(() => combineVersionJobs([...a, ...b]));
  });
});
