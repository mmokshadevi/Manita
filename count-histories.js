/**
 * Two frozen record models. Run with Node.js 20+ (no libraries needed).
 *   node count-histories.js           # table in the accompanying note
 *   node count-histories.js --quick   # small demonstration
 * Randomness selects the world. Once selected, the order and all paths are fixed.
 */
"use strict";
const assert = require("node:assert/strict");

// A fixed xoshiro128** stream for reproducible examples.
function generator(seed) {
  let a = 0x12345678, b = 0x9abcdef0, c = 0x347bd28f, d = seed >>> 0;
  function rotate(x, k) { return (x << k) | (x >>> (32 - k)); }
  function random() {
    const value = Math.imul(rotate(Math.imul(b, 5), 7), 9) >>> 0;
    const temp = b << 9;
    c ^= a;
    d ^= b;
    b ^= c;
    a ^= d;
    c ^= temp;
    d = rotate(d, 11);
    return (value + 0.5) / 4294967296;
  }
  for (let i = 0; i < 32; i++) random();
  return random;
}

// Sum independent Poisson(<=24) variables to avoid floating-point underflow.
function poisson(mean, random) {
  let count = 0;
  for (let left = mean; left > 0; left -= 24) {
    const floor = Math.exp(-Math.min(24, left));
    let mass = random();
    while (mass > floor) {
      count++;
      mass *= random();
    }
  }
  return count;
}

// Longest common ordering of labels in two lists. A sorted list of the
// smallest possible second ranks ending each length gives the exact answer.
function longestInTwoLists(points) {
  const tails = [];
  // Break equal first ranks in reverse order to prevent false strict chains.
  points.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
  for (const [, v] of points) {
    let lo = 0, hi = tails.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (tails[mid] < v) lo = mid + 1;
      else hi = mid;
    }
    tails[lo] = v;
  }
  return tails.length;
}

// The book of cut pairs has endpoints (0,0), P=(4,4), B=(16,4), Q=(16,16).
// Two independent random keys induce the two orders. The keys are forgotten
// after selecting the three sublists and sorting. Units here are sixteenths.
function twoLists(size, random) {
  const early = [], late = [], guest = [];
  for (let i = 0; i < size; i++) {
    const entry = [random(), random()];
    const [u, v] = entry;
    if (u < 0.25 && v < 0.25) early.push(entry);
    if (u > 0.25 && v > 0.25) late.push(entry);
    if (v < 0.25) guest.push(entry);
  }
  return count(early, late, guest, longestInTwoLists);
}

// Only raw channel totals and the two components of their overlap are used
// to select histories. A possible batch can be added iff its Gram matrix
// is positive semidefinite. Random interior records avoid equality almost surely.
function before(a, b) {
  const u = b[0] - a[0], v = b[1] - a[1];
  const x = b[2] - a[2], y = b[3] - a[3];
  return u > 0 && v > 0 && x*x + y*y < u*v;
}

// For named boundary records, equality matters. This comparison uses >=.
function includes(a, b) {
  const u = b[0] - a[0], v = b[1] - a[1];
  const x = b[2] - a[2], y = b[3] - a[3];
  return u >= 0 && v >= 0 && x*x + y*y <= u*v;
}
const balanced = t => [t, t, 0, 0];
const zero = balanced(0), unit = balanced(1);

// Rejection sample. The overlap magnitude is at most 1/2 by the
// arithmetic-geometric mean applied to each half of the full record.
function sampleSummary(random) {
  while (true) {
    const raw = [random(), random(), random()-0.5, random()-0.5];
    if (before(zero, raw) && before(raw, unit)) return raw;
  }
}

// Longest chain by dynamic programming. Process by increasing first total and
// find the deepest preceding level containing a compatible member.
function longestInSummaries(points) {
  const levels = [];
  points.sort((a, b) => a[0] - b[0]);
  for (const point of points) {
    let depth = levels.length;
    search: while (depth > 0) {
      const candidates = levels[depth - 1];
      for (let i = 0; i < candidates.length; i++) {
        if (before(candidates[i], point)) break search;
      }
      depth--;
    }
    if (depth === levels.length) levels.push([]);
    levels[depth].push(point);
  }
  return levels.length;
}

// Find both boundary tags by testing the reference book, with no speed,
// distance, eigenvalue or predicted clock reading in the search.
function echoTags(B) {
  const book = Array.from({length: 17}, (_,i) => balanced(i/16));
  const p = book.findLastIndex(row => includes(row, B));
  const q = book.findIndex(row => includes(B, row));
  return [p,q];
}

function channelExperiment(size, random, B) {
  const [send, receive] = echoTags(B);
  assert.equal(receive, 16);
  const P = balanced(send/16);
  const early = [], late = [], guest = [];
  for (let i = 0; i < size; i++) {
    const point = sampleSummary(random);
    if (before(point, P)) early.push(point);
    if (before(P, point)) late.push(point);
    if (before(point, B)) guest.push(point);
  }
  return count(early, late, guest, longestInSummaries);
}

function twoChannels(size, random) {
  return channelExperiment(size, random, [1, 0.25, 0, 0]);
}

function mixedChannels(size, random) {
  return channelExperiment(size, random, [0.75, 0.5, 0.25, 0.25]);
}

function slowerCase(size, random) {
  return channelExperiment(size, random, [1, 9/16, 0, 0]);
}

// Each leg uses one hop to its specified final marker, in addition to
// all the hops to the randomly selected interior records. A passes through P.
function count(early, late, guest, longest) {
  const p = longest(early) + 1;
  const q = p + longest(late) + 1;
  const n = longest(guest) + 1;
  return {p, n, q};
}

function brute(points, ordered) {
  // Independent algorithm for small test instances.
  const sorted = [...points].sort((a, b) => a[0] - b[0]);
  const heights = [];
  for (let j = 0; j < sorted.length; j++) {
    let h = 1;
    for (let i = 0; i < j; i++) {
      if (ordered(sorted[i], sorted[j])) h = Math.max(h, heights[i] + 1);
    }
    heights.push(h);
  }
  return Math.max(0, ...heights);
}

function check() {
  const random = generator(5328);
  const rises = (a, b) => a[0] < b[0] && a[1] < b[1];
  for (let size = 0; size < 76; size++) {
    const keys = Array.from({length: size}, () => [random(), random()]);
    const records = Array.from({length: size}, () => sampleSummary(random));
    assert.equal(longestInTwoLists([...keys]), brute(keys, rises));
    assert.equal(longestInSummaries([...records]), brute(records, before));
    // Independent check, outside the path-finding algorithm.
    for (const a of records) for (const b of records) {
      const mean = ((b[0]+b[1]) - (a[0]+a[1]))/2;
      const contrast = ((b[0]-b[1]) - (a[0]-a[1]))/2;
      const off = (b[2]-a[2])**2 + (b[3]-a[3])**2;
      assert.equal(before(a, b), mean > 0 && mean**2 > contrast**2 + off);
    }
  }
  assert.equal(longestInTwoLists([[1, 1], [1, 2], [2, 2]]), 2);
  assert.deepEqual(echoTags([1,0.25,0,0]), [4,16]);
  assert.deepEqual(echoTags([0.75,0.5,0.25,0.25]), [4,16]);
  assert.deepEqual(echoTags([1,9/16,0,0]), [9,16]);
}

function run(model, mean, worlds, seed) {
  const random = generator(seed);
  let totalT = 0, totalN = 0, totalShort = 0, sumError = 0, squaredError = 0;
  const pairs = [];
  for (let i = 0; i < worlds; i++) {
    const {p, n, q} = model(poisson(mean, random), random);
    const T = (p+q)/2;
    const error = Math.abs(n*n-p*q)/(T*T);
    totalT += T;
    totalN += n;
    pairs.push([T,n]);
    totalShort += Math.ceil(n/2);  // same outside markers, skip alternate interior stops
    sumError += error;
    squaredError += error*error;
  }
  const average = sumError/worlds;
  const standardError = Math.sqrt(Math.max(0, squaredError/worlds - average**2)/(worlds-1));
  const ratio = totalN/totalT;
  const varianceSum = pairs.reduce((sum,[T,n]) => sum + (n-ratio*T)**2, 0);
  const ratioSE = Math.sqrt(varianceSum * worlds/(worlds-1))/totalT;
  const stats = [totalT/worlds, totalN/worlds, totalN/totalT, totalShort/totalT,
    average, standardError, ratioSE].map(v => v.toFixed(5));
  console.log([model.name, mean, worlds, ...stats].join(","));
}

// Independent calibration for the slower test. At a fixed overall density,
// a balanced interval of scale r is a scaled unit interval with r^4 times
// the expected population. This calibration assumes no linear clock law.
function balancedCalibration(mean, worlds) {
  const random = generator(mean + 821);
  const samples = [];
  function fullClock(r) {
    const size = poisson(mean * r**4, random);
    const points = Array.from({length: size}, () => sampleSummary(random));
    return 1 + longestInSummaries(points);
  }
  for (let i = 0; i < worlds; i++) {
    samples.push([fullClock(9/16), fullClock(7/16), fullClock(12/16)]);
  }
  const [early, late, guest] = [0,1,2].map(j =>
    samples.reduce((sum, row) => sum + row[j], 0)/worlds);
  const T = early + late/2;
  const ratio = guest/T;
  const variance = samples.reduce((sum, [a,b,n]) =>
    sum + (n-ratio*(a+b/2))**2, 0) / (worlds-1);
  console.log([mean, worlds, early, late, guest, T, ratio, Math.sqrt(variance/worlds)/T].join(","));
}

check();
const quick = process.argv.includes("--quick");
if (process.argv.includes("--calibrate")) {
  console.log("meanWorldSize,worlds,mean9,mean7,mean12,meanT,ratio,SE_ratio");
  balancedCalibration(256, quick ? 20 : 4000);
  balancedCalibration(4096, quick ? 10 : 1200);
  if (!quick) balancedCalibration(65536, 250);
} else {
  console.log("model,meanWorldSize,worlds,meanT,meanN,meanN_over_meanT,skippedRatio,meanAbsResidual,SE_residual,SE_ratio");
  const demo = [[256, 20], [4096, 10]];
  const listRuns = [[256, 2000], [4096, 500], [65536, 200], [1048576, 20]];
  const channelRuns = [[256, 2000], [4096, 500], [65536, 100]];
  for (const [m, n] of (quick ? demo : listRuns)) run(twoLists, m, n, m + 193);
  for (const [m, n] of (quick ? demo : channelRuns)) run(twoChannels, m, n, m + 197);
  for (const [m, n] of (quick ? demo : channelRuns)) run(mixedChannels, m, n, m + 199);
  for (const [m, n] of (quick ? demo : channelRuns)) run(slowerCase, m, n, m + 211);
}
