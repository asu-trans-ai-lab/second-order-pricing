// Check the dashboard against Version 6.4 of the paper.   Run: node dashboard/check_dashboard.js
// Loads the page's data and model scripts (no browser needed), recomputes each number a panel shows, and compares it
// with the value the paper and the labs state. Exits 1 if any differs.
const fs = require("fs"), path = require("path"), vm = require("vm");
const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const grab = id => html.match(new RegExp(`<script id="${id}">([\\s\\S]*?)</script>`))[1];
const ctx = {};
vm.createContext(ctx);
vm.runInContext(grab("data") + "\n" + grab("model") + "\nthis.out = { DATA, EX1, ex1, ex1L, rhoV, bowl, bowlScan, bowlCorners, EX2COLS, colName, ex2, ex2Optimum, tourNumbers, NET, pathNodes, pathFromArcs, ex2Pair };", ctx);
const M = ctx.out;
let n = 0, bad = 0;
function check(label, got, want, tol = 1e-6) {
  const ok = typeof want === "number" ? Math.abs(got - want) <= tol : JSON.stringify(got) === JSON.stringify(want);
  n++; if (!ok) bad++;
  console.log(`  [${ok ? "ok  " : "DIFF"}] ${label}: want ${JSON.stringify(want)}, page ${typeof got === "number" ? +got.toFixed(6) : JSON.stringify(got)}`);
}
const section = s => console.log("\n" + s);

section("One price (Lesson 1)");
check("L(2) = z", M.ex1L(2), 7);
let top = [-Infinity, 0]; for (let m = 0; m <= 4.0001; m += 0.01) { const L = M.ex1L(m); if (L > top[0] + 1e-12) top = [L, m]; }
check("max of L over the price", top[0], 7); check("at the price", top[1], 2, 1e-6);

section("Square the miss (Lesson 2) and the proof (Lesson 2c)");
check("q at rho = 6 (Exercise 5)", M.ex1(2, 6).q, 10);
check("q at rho = 12", M.ex1(2, 12).q, 13);
check("q at rho = 11.99 = 7 + 11.99/2", M.ex1(2, 11.99).q, 7 + 11.99 / 2);
const T2 = { "1-2-4-6": [4, 11, 107], "a": [1, 7, 13], "1-3-4-6": [3, 22, 76], "c": [0, 13, 13] };
const e12 = M.ex1(2, 12);
for (const [k, [r, pc, w]] of Object.entries(T2)) {
  const row = e12.rows.find(x => x.name === k || x.name.startsWith(k + " ="));
  check(`Table 2, ${k}: miss, priced cost, worth`, [row.r, row.pc, row.w], [r, pc, w]);
}
const e4 = M.ex1(2, 4), miss4 = e4.rows.filter(x => x.r !== 0);
check("Step 2 at rho = 4: least worth among misses = L + rho/2 = 9", Math.min(...miss4.map(x => x.w)), 9);
const e14 = M.ex1(2, 14);
check("node rule t = 14: minimizer c, r = 0", [e14.rows[e14.m].name[0], e14.rows[e14.m].r], ["c", 0]);
check("rho_v at the LP price", M.rhoV(r => M.ex1(2, r).q, 13, 12), 12, 1e-6);
check("caution: mu = 0, rho = 1 gives q below z", M.ex1(0, 1).q < 7, true);

section("The bowl (Figure 4, panels 5-6)");
for (const [rho, k] of [[14, { none: 14, a: 14, c: 13, both: 18 }], [4, { none: 9, a: 9, c: 13, both: 13 }]]) {
  const got = M.bowlCorners(rho);
  check(`rho = ${rho}: corners none, a, c, a and c`, [got.none, got.a, got.c, got.both], [k.none, k.a, k.c, k.both]);
}
check("rho = 14: bound 13 at c", [M.bowlCorners(14).bound, M.bowlCorners(14).at], [13, "c"]);
check("rho = 14: bottom of the bowl, 8.7 (figure's grid)", +M.bowlScan(14).bottom.toFixed(1), 8.7);

section("Two vehicles (Lesson 3, Example 2)");
check("columns per vehicle", M.EX2COLS.length, 15);
check("of which with the passenger", M.EX2COLS.filter(c => c.P).length, 6);
const opt = M.ex2Optimum();
check("v and the optimal pair", [opt.val, [M.colName(opt.a), M.colName(opt.b)].sort()], [28, ["1-3-2-4-6 with P", "1-3-2-5-6"]]);
for (const [rho, q] of [[0, 18], [4, 22], [8, 24], [10, 25], [16, 28]]) check(`q at rho = ${rho}, LP prices`, M.ex2(2, 4, rho).q, q);
const b10 = M.ex2(2, 4, 10).best;
check("minimizer at rho = 10", [M.colName(b10.a), M.colName(b10.b)].sort(), ["1-2-5-6", "1-3-2-4-6 with P"]);
const b17 = M.ex2(2, 4, 17).best;
check("rho = 17: all misses 0, a certificate worth v", [b17.rP, ...b17.rT, b17.w], [0, 0, 0, 28]);
check("rho_v at the LP prices", M.rhoV(r => M.ex2(2, 4, r, 1).q, 28, 20), 16, 1e-6);

section("Gap measures (Table 11 data)");
const G = M.DATA.gap, at = (e, f) => G[e].find(r => Math.abs(r[0] - f) < 1e-9);
for (const [e, f, c] of [["1", 0.1, 10], ["1", 0.5, 50], ["2", 0.1, 20], ["2", 0.5, 70], ["4", 0.5, 64.3], ["5, normal demand", 0.1, 39.2], ["5, normal demand", 0.5, 88.4]])
  check(`Example ${e}: gap closed at ${100 * f}% of rho*`, +at(e, f)[3].toFixed(1), c);
let floorOK = true; for (const e in G) for (const r of G[e]) floorOK = floorOK && r[3] >= 100 * r[0] - 1e-6;
check("every curve on or above the floor of Lemma 2", floorOK, true);

section("Merged states (Table 12)");
const T12 = [["No merging", 38078, 556000, 100.0, "certificate"], ["Flow rows exact, volume rows in bands of 32", 34334, 556000, 100.0, "certificate"],
  ["All rows in bands of 4", 18761, 554346.2, 96.1, "feasible 556,000"], ["All rows in bands of 8", 9456, 513508.2, 0.0, "feasible 556,000"],
  ["Flow rows merged whole", 37886, 529843.4, 38.4, "infeasible"]];
M.DATA.table12.rows.forEach((r, i) => check(`${T12[i][0]}: cells, bound, gap closed, choice`, r, T12[i]));
check("value cells at 1.01 rho*, eps = 0.5: 37,886 cells, 100% closed", [M.DATA.value_cells["1.01"][5][1], M.DATA.value_cells["1.01"][5][3]], [37886, 100]);

section("Rail regions (Tables 16-17)");
const R = M.DATA.rail;
for (const [k, v, z, cols, rv, yards] of [
  ["AL6", 4581195, 4214523, [[4.05, 49.4], [3.33, 58.4], [2.13, 73.4], [0.13, 98.4]], 51.6, ["-", "Brosnan", "Boyles; Union City", "FR"]],
  ["GA5", 4245374, 4178902, [[0.09, 94.5], [0.0, 100.0], [0.0, 100.0], [0.0, 100.0]], 3.8, ["-", "Brosnan", "Auburn", "FR"]]]) {
  check(`${k}: v and z`, [Math.round(R[k].v), Math.round(R[k].z)], [v, z]);
  check(`${k}: gap left and closed at 1, 10, 25, 50% of rho*`, R[k].rows.map(r => [+r[1].toFixed(2), +r[2].toFixed(1)]), cols);
  check(`${k}: rho_v as a share of rho*`, +R[k].rho_v_share.toFixed(1), rv);
  check(`${k}: yards branched, layer by layer`, R[k].tree.map(r => r[1]), yards);
}

section("Guided tour (each number its text states)");
const N = M.tourNumbers();
check("Example 1: limit, LP price, bound L, optimum v, gap", [N.T, N.mu, N.L, N.v, N.gap], [14, 2, 7, 13, 6]);
check("at mu = 2, rho = 0: paths a and b tie", N.tie0, ["a", "b"]);
check("at rho = 6: the bound", N.q6, 10);
check("rho* = 2(v - L)", N.rs, 12);
check("at rho = rho*: paths a and c tie", N.tieRs, ["a", "c"]);
check("above rho*: c alone, on time", N.after, [["c", 0]]);
check("Example 2 at the LP prices: prices, bound at rho = 0", [N.muT, N.muP, N.q0], [2, 4, 18]);
check("Example 2 at rho = 0: pairs tied at the bound", N.pairs0, 7);
check("Example 2: bound at rho = 4, 8, 10", N.qs, [22, 24, 25]);
check("Example 2: v and rho_v", [N.v2, N.rv2], [28, 16], 1e-6);
check("Example 2 at rho = 17: a certificate worth v", N.cert2, true);
check("Table 12: flow rows exact (cells, gap closed)", N.exact, [34334, 100]);
check("Table 12: flow rows merged whole (cells, gap closed)", N.whole, [37886, 38.4]);
check("Example 5, normal demand: gap closed at 10% and 50% of rho*", [+N.g10.toFixed(1), +N.g50.toFixed(1)], [39.2, 88.4]);

check("the network of Figure 2: arc sums give each path's cost and time (9 paths)",
  M.EX1.paths.every(([n, c, t]) => JSON.stringify(M.pathFromArcs(M.pathNodes(n))) === JSON.stringify([c, t])), true);
check("Example 2's columns follow the same arcs (15 columns)",
  M.EX2COLS.every(k => JSON.stringify(M.pathFromArcs(M.pathNodes(M.colName(k)))) === JSON.stringify([k.c, k.t])), true);
let hand = true; for (let r = 0; r <= 24.0001; r += 0.5) hand = hand && Math.abs(M.ex1(2, r).q - Math.min(7 + r / 2, 13)) < 1e-9;
check("the hand line q = min{7 + rho/2, 13} at mu = 2, rho = 0 to 24 (49 points)", hand, true);
const b17h = M.ex2(2, 4, 17).best;
check("the hand line at rho = 17: costs 13 + 15, no extra", [b17h.a.c + b17h.b.c, b17h.f], [28, 0]);

console.log(`\nDashboard: ${bad ? `${bad} of ${n} numbers differ` : `all ${n} numbers match the paper`}`);
process.exit(bad ? 1 : 0);
