// F1 slides: one connected 10-minute story (setup -> model -> q, q' -> k, h -> credibility).
//
//   NODE_PATH=<folder containing node_modules/pptxgenjs> PPTX_SKILL=<pptx skill folder, for scripts/apply_theme.js> \
//       node code/module8/F1/build_slides.js OUT.pptx [--force]
//
// Numbers are those of the F1 write-up (frozen commit 82fafd4); figures come from slides_figures.py.
// This builds the FIRST DRAFT only. After the team edits the deck in PowerPoint, do not rebuild over it:
// the script refuses to overwrite an existing file unless --force is given.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const out = process.argv[2];
if (!out) { console.error("usage: node build_slides.js OUT.pptx [--force]"); process.exit(2); }
if (fs.existsSync(out) && !process.argv.includes("--force")) {
	console.error(`${out} exists (maybe edited in PowerPoint); pass --force to overwrite`); process.exit(1);
}
const REPO = path.resolve(__dirname, "../../..");
const FIG = (name) => path.join(REPO, "docs/figures/module_08/slides", name);
const COMMIT = "82fafd4";

const THEME = {
	name: "Thermal Wave",
	headFontFace: "Cambria",
	bodyFontFace: "Calibri",
	colors: {
		dk1: "1F2A33", lt1: "FFFFFF", dk2: "14213D", lt2: "EEF2F5",
		accent1: "C0392B", accent2: "1B7F8C", accent3: "E66101", accent4: "5C6B73", accent5: "2E8B57", accent6: "B8860B",
		hlink: "1B7F8C", folHlink: "5C6B73",
	},
};
// Sensor colours, the same as in the figures (warm at the TEC end -> cool at the tip).
const SENSOR = ["B2182B", "E66101", "B8860B", "1B7F8C", "2C3E80"];
const HEAT_BRIGHT = "FF8A5B", ICE = "C9D3E0";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";          // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Kyle Chen, Muhammad Hasan";
pres.title = "Measuring heat flow in an aluminium rod with a temperature wave";
const C = pres.SchemeColor;
const S = pres.shapes;
const MATH = "+mj-lt";                 // equations in the theme heading font (Cambria)

// ---------- layouts ----------
pres.defineSlideMaster({
	title: "TITLE_DARK",
	background: { color: C.text2 },
	objects: [
		{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 6.7, h: 2.3, fontSize: 38, bold: true,
			color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
	],
});
pres.defineSlideMaster({
	title: "CONTENT",
	background: { color: C.background1 },
	objects: [
		{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.32, w: 9.5, h: 1.1, fontSize: 28, bold: true,
			color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
		{ text: { text: `Chen and Hasan · PHYS 39a F1 · data and code at commit ${COMMIT}`,
			options: { x: 0.6, y: 7.02, w: 8.0, h: 0.3, fontSize: 10, color: C.accent4, margin: 0, valign: "middle" } } },
	],
	slideNumber: { x: 12.33, y: 7.02, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
	title: "CLOSING_DARK",
	background: { color: C.text2 },
	objects: [
		{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.9, fontSize: 32, bold: true,
			color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
	],
});

// ---------- helpers ----------
const PARTS = ["Setup", "Model", "q, q′", "k, h", "Check"];
function tracker(slide, current) {
	const x0 = 10.45, y = 0.38, d = 0.34, step = 0.5;
	slide.addShape(S.LINE, { x: x0 + d / 2, y: y + d / 2, w: step * 4, h: 0, line: { color: C.background2, width: 2 },
		objectName: "story track" });
	PARTS.forEach((label, i) => {
		const on = i + 1 === current;
		slide.addShape(S.OVAL, { x: x0 + i * step, y, w: d, h: d, objectName: `story step ${i + 1}`,
			fill: { color: on ? C.accent1 : C.background2 }, line: { color: on ? C.accent1 : C.background2, width: 1 } });
		slide.addText(String(i + 1), { x: x0 + i * step, y, w: d, h: d, isTextBox: true, margin: 0, align: "center",
			valign: "middle", fontSize: 13, bold: true, color: on ? C.background1 : C.accent4 });
		slide.addText(label, { x: x0 + i * step - 0.08, y: y + d + 0.04, w: d + 0.16, h: 0.22, isTextBox: true, margin: 0,
			align: "center", fontSize: 10, bold: on, color: on ? C.accent1 : C.accent4 });
	});
}
function card(slide, x, y, w, h, opts = {}) {
	slide.addShape(S.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: opts.fill || C.background2,
		transparency: opts.transparency || 0 }, line: { color: opts.line || (opts.fill || C.background2), width: 0.75 },
		objectName: opts.name || "card" });
}
function arrow(slide, x, y, w, h, opts = {}) {
	// opts.head: "end" (default), "begin", "both" or "none"
	const head = opts.both ? "both" : (opts.head || "end");
	const line = { color: opts.color || C.accent4, width: opts.width || 2, dashType: opts.dash || "solid" };
	if (head === "end" || head === "both") line.endArrowType = "triangle";
	if (head === "begin" || head === "both") line.beginArrowType = "triangle";
	slide.addShape(S.LINE, { x, y, w, h, flipV: !!opts.flipV, objectName: opts.name || "arrow", line });
}
// Non-breaking spaces so a number never wraps away from its unit, its ± or its "=".
const NB = "\u00A0";
function nb(t) {
	return String(t)
		.replace(/(\d) (W\/|°C|%|mm|rad|kg|J\/|kΩ|V\b|s\b|m²|m\b)/g, `$1${NB}$2`)
		.replace(/ ± /g, `${NB}±${NB}`)
		.replace(/(\S) = (?=[\d−-])/g, `$1${NB}=${NB}`)
		.replace(/(\d) – (\d)/g, `$1–$2`);
}
function fixText(x) {
	if (typeof x === "string") return nb(x);
	if (Array.isArray(x)) return x.map((r) => (r && typeof r === "object" && "text" in r ? { ...r, text: nb(r.text) } : r));
	return x;
}
const _addSlide = pres.addSlide.bind(pres);
pres.addSlide = (opts) => {
	const sl = _addSlide(opts);
	const _addText = sl.addText.bind(sl);
	sl.addText = (text, o) => _addText(fixText(text), o);
	return sl;
};
const sub = (t) => ({ text: t, options: { subscript: true } });
const sup = (t) => ({ text: t, options: { superscript: true } });
const run = (t, o = {}) => ({ text: t, options: o });
function numberBadge(slide, x, y, n, color) {
	slide.addShape(S.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: color || C.accent1 }, line: { color: color || C.accent1 },
		objectName: `badge ${n}` });
	slide.addText(String(n), { x, y, w: 0.42, h: 0.42, isTextBox: true, margin: 0, align: "center", valign: "middle",
		fontSize: 15, bold: true, color: C.background1 });
}
function stepRow(slide, x, y, w, n, head, body, opts = {}) {
	numberBadge(slide, x, y + 0.02, n, opts.color);
	slide.addText([run(head, { bold: true, fontSize: 15, color: C.text1, breakLine: true }), ...[].concat(body)],
		{ x: x + 0.58, y, w: w - 0.58, h: opts.h || 1.2, isTextBox: true, margin: 0, valign: "top", fontSize: 14,
			color: C.text1, paraSpaceAfter: 2 });
}

// ---------- 1. title ----------
pres.addSection({ title: "Title" });
{
	const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Title" });
	s.addText("Measuring Heat Flow in an Aluminium Rod with a Temperature Wave", { placeholder: "title" });
	s.addText("Thermal conductivity and side heat loss from periodic heating · PHYS 39a, Module 8 (F1)",
		{ x: 0.6, y: 3.85, w: 6.4, h: 0.75, isTextBox: true, margin: 0, fontSize: 18, color: ICE, valign: "top" });
	s.addText([run("Kyle Chen · Muhammad Hasan", { bold: true, fontSize: 20, color: "FFFFFF", breakLine: true }),
		run(`December 2026 · data and code: github.com/hasanm720/Module1, commit ${COMMIT}`, { fontSize: 13, color: ICE })],
		{ x: 0.6, y: 4.95, w: 6.4, h: 0.9, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 4 });
	s.addImage({ path: FIG("hero_wave_300s.png"), x: 7.25, y: 1.35, w: 5.55, h: 4.12,
		altText: "Measured temperatures at the five rod sensors during the 300 s run: the swing shrinks and lags along the rod" });
	s.addText("Measured at τ = 300 s: the swing shrinks and arrives later from T1 (x = 0, red) to T6 (201 mm, blue)",
		{ x: 7.25, y: 5.6, w: 5.55, h: 0.6, isTextBox: true, margin: 0, fontSize: 12, color: ICE, valign: "top" });
	s.addNotes([
		"KYLE · 0:15",
		"- Team and question: how fast heat spreads along an aluminium rod (k) and leaks from its sides (h).",
		"- Method: drive one end with a temperature wave, watch it shrink and lag along the rod (picture on the right is real data).",
		"- Hand-off plan: Kyle = setup and model (slides 1-5); Muhammad = data, results, credibility (slides 6-11).",
	].join("\n"));
}

// ---------- 2. apparatus ----------
pres.addSection({ title: "1 Experiment" });
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "1 Experiment" });
	s.addText("A PI-controlled TEC drives one end of the rod; six thermistors record the response", { placeholder: "title" });
	tracker(s, 1);
	// Signal chain (left column).
	const box = (y, h, head, body, name) => {
		card(s, 0.6, y, 3.3, h, { name });
		s.addText([run(head, { bold: true, fontSize: 15, breakLine: true }), run(body, { fontSize: 13, color: C.accent4 })],
			{ x: 0.75, y: y + 0.06, w: 3.05, h: h - 0.12, isTextBox: true, margin: 0, valign: "middle", color: C.text1 });
	};
	box(1.6, 0.85, "Python GUI (laptop)", "sends the setpoint and a heartbeat; plots and saves", "GUI");
	box(2.85, 0.85, "Arduino Uno", "PI loop and safety limits; reads 6 thermistors", "Arduino");
	box(4.1, 0.7, "IBT-2 H-bridge", "12 V, either polarity", "H-bridge");
	arrow(s, 2.25, 2.45, 0, 0.4, { both: true, name: "USB link" });
	s.addText("USB serial: one 18-field record every 0.68 s", { x: 2.4, y: 2.5, w: 3.9, h: 0.3, isTextBox: true, margin: 0,
		fontSize: 12, color: C.accent4, valign: "middle" });
	arrow(s, 2.25, 3.7, 0, 0.4, { name: "PWM link" });
	s.addText("PWM: D9 heat · D10 cool", { x: 2.4, y: 3.75, w: 3.0, h: 0.3, isTextBox: true, margin: 0, fontSize: 12,
		color: C.accent4, valign: "middle" });
	arrow(s, 2.22, 4.8, 0, 0.2, { name: "power link" });
	s.addText("±12 V", { x: 2.35, y: 4.78, w: 0.8, h: 0.25, isTextBox: true, margin: 0, fontSize: 12, color: C.accent4,
		valign: "middle" });
	// Rod, TEC and sensors (scale: 300 mm of rod = 5.9 in).
	const rx0 = 2.45, rx1 = 8.35, ry = 5.25, rh = 0.36, mm = (rx1 - rx0) / 300;
	s.addShape(S.RECTANGLE, { x: 1.55, y: 5.0, w: 0.45, h: 0.86, fill: { color: C.accent4 }, line: { color: C.accent4 },
		objectName: "heat sink" });
	s.addShape(S.RECTANGLE, { x: 2.0, y: 5.0, w: 0.45, h: 0.86, fill: { color: C.accent1 }, line: { color: C.accent1 },
		objectName: "TEC" });
	s.addText("TEC", { x: 2.0, y: 5.0, w: 0.45, h: 0.86, isTextBox: true, margin: 0, align: "center", valign: "middle",
		fontSize: 12, bold: true, color: C.background1 });
	s.addText("heat sink", { x: 0.6, y: 5.25, w: 0.9, h: 0.36, isTextBox: true, margin: 0, align: "right", valign: "middle",
		fontSize: 11, color: C.accent4 });
	s.addShape(S.RECTANGLE, { x: rx0, y: ry, w: rx1 - rx0, h: rh, fill: { color: "B8C1C8" }, line: { color: "9AA5AE", width: 0.75 },
		objectName: "aluminium rod" });
	const holes = [16.78, 67.08, 117.74, 167.10, 217.73], tags = ["T1", "T2", "T3", "T4", "T6"], xs = [0, 50, 101, 150, 201];
	holes.forEach((h, i) => {
		const cx = rx0 + h * mm;
		s.addShape(S.OVAL, { x: cx - 0.09, y: ry + rh / 2 - 0.09, w: 0.18, h: 0.18, fill: { color: SENSOR[i] },
			line: { color: "FFFFFF", width: 1 }, objectName: `sensor ${tags[i]}` });
		s.addText([run(tags[i], { bold: true, color: SENSOR[i], breakLine: true }), run(`${xs[i]} mm`, { color: C.accent4, fontSize: 11 })],
			{ x: cx - 0.4, y: ry + rh + 0.06, w: 0.8, h: 0.5, isTextBox: true, margin: 0, align: "center", valign: "top", fontSize: 12 });
	});
	s.addText("insulated tip", { x: rx1 - 1.3, y: ry - 0.36, w: 1.3, h: 0.3, isTextBox: true, margin: 0, align: "right",
		fontSize: 11, italic: true, color: C.accent4 });
	s.addText("6061-T6 aluminium · d = 12.7 mm · 300 mm long · x measured from T1", { x: rx0, y: 6.45, w: 5.9, h: 0.3,
		isTextBox: true, margin: 0, fontSize: 12, color: C.accent4 });
	// Thermistor wiring: an elbow from the rod (at T4) up and back to the Arduino.
	const wx = rx0 + 167.10 * mm;
	arrow(s, wx, 3.27, 0, ry - 3.27, { head: "none", dash: "dash", color: C.accent4, width: 1.5, name: "wiring up" });
	arrow(s, 3.95, 3.27, wx - 3.95, 0, { head: "begin", dash: "dash", color: C.accent4, width: 1.5, name: "wiring to Arduino" });
	s.addText("6 thermistor dividers → Arduino A0–A5", { x: wx + 0.12, y: 3.9, w: 8.6 - wx - 0.12, h: 0.55, isTextBox: true,
		margin: 0, fontSize: 12, color: C.accent4, valign: "middle" });
	// Fact cards (right column).
	const facts = [
		["Measure", "6 × 100 kΩ NTC thermistors in dividers, each averaged over 1000 samples; common bath spread 0.45 °C"],
		["Control", [run("PI on the TEC sensor, on the Arduino: K"), sub("p"), run(" = 25 PWM/°C, K"), sub("i"),
			run(" = 0.5 PWM/(°C·s); cooling × 2.83")]],
		["Record", "GUI shows all six channels live and saves every record unmodified"],
		["Safety", "output 0 at start · 60 °C TEC cutoff · 56 °C stop at the rod base · 2 s heartbeat timeout"],
	];
	facts.forEach(([head, body], i) => {
		const y = 1.6 + i * 1.32;
		card(s, 8.85, y, 3.95, 1.2, { name: `${head} card` });
		s.addText([run(head, { bold: true, fontSize: 15, color: C.accent1, breakLine: true }),
			...(Array.isArray(body) ? body : [run(body)])],
			{ x: 9.0, y: y + 0.1, w: 3.65, h: 1.0, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.text1,
				paraSpaceAfter: 2 });
	});
	s.addNotes([
		"KYLE · 1:15 — the hardware makes a boundary-value experiment we can measure",
		"- Chain: GUI sends the setpoint and a heartbeat over USB; Arduino runs the PI loop; H-bridge drives the TEC either way (heat or cool).",
		"- The TEC sets the temperature at one end (x = 0); the tip is free (insulated).",
		"- Six thermistors: TEC + five on the rod at 0, 50, 101, 150, 201 mm; read through dividers, averaged 1000 times.",
		"- Every record is saved unmodified; safety limits shut the output off (60 °C, 56 °C, 2 s timeout).",
	].join("\n"));
}

// ---------- 3. control ----------
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "1 Experiment" });
	s.addText("PI feedback makes the TEC track 40 ± 16 °C; feedforward alone (open loop) cannot", { placeholder: "title" });
	tracker(s, 1);
	s.addImage({ path: FIG("tracking_100s.png"), x: 0.55, y: 1.5, w: 12.2, h: 3.3,
		altText: "TEC temperature vs requested setpoint at 100 s for feedforward only, P only and PI control" });
	const cards = [
		["Feedforward only", "23 % of the requested swing, 71° late: nothing corrects the TEC's thermal lag", {}],
		["P only", "droops 1.9 °C and reaches 79 % of the swing: P needs a standing error to push heat", {}],
		["PI: meets every criterion", "mean error 0.00 °C · ratio 0.94 · lag 17°; also met at 200 and 300 s with the same gains",
			{ fill: C.accent1, transparency: 88, line: C.accent1 }],
	];
	cards.forEach(([head, body, o], i) => {
		const x = 0.6 + i * 4.15;
		card(s, x, 4.95, 3.95, 1.0, { ...o, name: `${head} card` });
		s.addText([run(head, { bold: true, fontSize: 15, color: i === 2 ? C.accent1 : C.text1, breakLine: true }), run(body)],
			{ x: x + 0.15, y: 5.02, w: 3.65, h: 0.88, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.text1,
				paraSpaceAfter: 2 });
	});
	s.addText([run("Criteria: |mean error| ≤ 1 °C, amplitude ratio 0.90–1.10, lag ≤ 20°.  "),
		run("The analysis uses the measured rod base T1 (x = 0) as the boundary", { bold: true }),
		run(", not the setpoint: at 300 s the TEC swings 16.0 °C but T1 only 8.7 °C.")],
		{ x: 0.6, y: 6.15, w: 12.2, h: 0.65, isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top" });
	s.addNotes([
		"KYLE · 1:10 — why we need PI control",
		"- Request: T_set = 40 + 16 sin(ωt). Feedforward alone: small, late swing (TEC is a slow low-pass element).",
		"- P only: steady droop, because P needs an error to produce heat.",
		"- PI: integral removes the mean error; raising Kp to 25 cut the lag to 17°. Same gains worked at 200 and 300 s.",
		"- Key idea: the boundary in the analysis is the measured T1, not the setpoint (TEC-rod contact shrinks and delays it).",
	].join("\n"));
}

// ---------- 4. model: energy balance ----------
pres.addSection({ title: "2 Model" });
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "2 Model" });
	s.addText("Energy conservation plus Fourier's law give a heat equation with side loss", { placeholder: "title" });
	tracker(s, 2);
	// Slice diagram.
	s.addShape(S.ROUNDED_RECTANGLE, { x: 0.8, y: 3.0, w: 5.3, h: 0.7, rectRadius: 0.06, fill: { color: "B8C1C8" },
		line: { color: "9AA5AE", width: 0.75 }, objectName: "rod segment" });
	s.addShape(S.RECTANGLE, { x: 3.05, y: 3.0, w: 0.8, h: 0.7, fill: { color: C.accent2, transparency: 55 },
		line: { color: C.accent2, width: 1.25 }, objectName: "slice dx" });
	s.addText("dx", { x: 3.05, y: 3.0, w: 0.8, h: 0.7, isTextBox: true, margin: 0, align: "center", valign: "middle",
		fontSize: 14, bold: true, italic: true, color: C.text1 });
	arrow(s, 1.75, 3.35, 1.25, 0, { color: C.accent1, width: 3, name: "heat in" });
	arrow(s, 3.9, 3.35, 1.25, 0, { color: C.accent1, width: 3, name: "heat out" });
	arrow(s, 3.25, 2.25, 0, 0.7, { color: C.accent2, width: 2.5, flipV: true, name: "side loss up" });
	arrow(s, 3.65, 2.25, 0, 0.7, { color: C.accent2, width: 2.5, flipV: true, name: "side loss up 2" });
	s.addText([run("side loss  ", { color: C.accent2, bold: true }), run("hP dx (T − T", { fontFace: MATH }), sub("∞"), run(")", { fontFace: MATH })],
		{ x: 1.6, y: 1.75, w: 4.2, h: 0.4, isTextBox: true, margin: 0, align: "center", valign: "middle", fontSize: 15 });
	s.addText([run("heat in", { color: C.accent1, bold: true, breakLine: true }), run("−kA ∂T/∂x at x", { fontFace: MATH })],
		{ x: 0.8, y: 3.82, w: 2.2, h: 0.65, isTextBox: true, margin: 0, align: "center", valign: "top", fontSize: 14 });
	s.addText([run("heat out", { color: C.accent1, bold: true, breakLine: true }), run("−kA ∂T/∂x at x + dx", { fontFace: MATH })],
		{ x: 3.9, y: 3.82, w: 2.3, h: 0.65, isTextBox: true, margin: 0, align: "center", valign: "top", fontSize: 14 });
	s.addText([run("stored  ", { bold: true }), run("ρcA dx ∂T/∂t", { fontFace: MATH })],
		{ x: 2.2, y: 4.6, w: 2.5, h: 0.4, isTextBox: true, margin: 0, align: "center", valign: "middle", fontSize: 14 });
	s.addText("stored = heat in − heat out − side loss", { x: 0.8, y: 5.1, w: 5.3, h: 0.4, isTextBox: true, margin: 0,
		align: "center", fontSize: 15, italic: true, color: C.accent4 });
	// Equations.
	s.addText([run("Fourier's law: heat flow = −kA ∂T/∂x. Per unit length:", { breakLine: true }),
		run("ρcA ∂T/∂t = kA ∂²T/∂x² − hP (T − T", { fontFace: MATH, fontSize: 20 }), { text: "∞", options: { subscript: true, fontFace: MATH, fontSize: 20 } },
		run(")", { fontFace: MATH, fontSize: 20 })],
		{ x: 6.75, y: 1.65, w: 6.05, h: 1.1, isTextBox: true, margin: 0, valign: "top", fontSize: 15, color: C.text1, paraSpaceAfter: 8 });
	s.addText([run("Divide by ρcA and let θ = T − T"), sub("∞"), run(":")],
		{ x: 6.75, y: 2.85, w: 6.05, h: 0.35, isTextBox: true, margin: 0, fontSize: 14, color: C.accent4 });
	card(s, 6.75, 3.3, 6.05, 0.95, { name: "heat equation box" });
	s.addText("∂θ/∂t = κ ∂²θ/∂x² − νθ", { x: 6.75, y: 3.3, w: 6.05, h: 0.95, isTextBox: true, margin: 0, align: "center",
		valign: "middle", fontSize: 30, fontFace: MATH, color: C.text1 });
	s.addText([run("κ = k / (ρc)", { fontFace: MATH, bold: true }), run("   thermal diffusivity (m²/s)", { color: C.accent4, breakLine: true }),
		run("ν = hP / (ρcA) = 4h / (ρc d)", { fontFace: MATH, bold: true }), run("   side-loss rate (1/s)", { color: C.accent4 })],
		{ x: 6.75, y: 4.45, w: 6.05, h: 1.0, isTextBox: true, margin: 0, valign: "top", fontSize: 17, color: C.text1, paraSpaceAfter: 8 });
	const chips = [
		[run("1-D rod: Biot number hd/(4k) ≈ 4 × 10"), sup("−4"), run(", far below 0.1")],
		[run("constant k, ρ, c and h; uniform room temperature T"), sub("∞")],
		[run("insulated tip at x = L = 283 mm (T1 → tip)")],
	];
	chips.forEach((t, i) => {
		const x = 0.6 + i * 4.15;
		card(s, x, 5.85, 3.95, 0.8, { name: `assumption ${i + 1}` });
		s.addText(t, { x: x + 0.15, y: 5.85, w: 3.65, h: 0.8, isTextBox: true, margin: 0, valign: "middle", fontSize: 14, color: C.text1 });
	});
	s.addNotes([
		"KYLE · 1:00 — where the rod equation comes from",
		"- Take a thin slice dx: energy stored = conduction in − conduction out − loss through the side surface.",
		"- Conduction: Fourier's law, flux = −k ∂T/∂x. Side loss: convection h × perimeter × (T − T∞).",
		"- Divide by ρcA: one equation with two rod properties, κ (how fast heat spreads) and ν (how fast it leaks out).",
		"- Assumptions: 1-D (tiny Biot number), constant properties, insulated tip.",
	].join("\n"));
}

// ---------- 5. model: wave solution ----------
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "2 Model" });
	s.addText([run("A sinusoidal base sends a wave that shrinks as e"), sup("−qx"), run(" and lags by q′x")], { placeholder: "title" });
	tracker(s, 2);
	s.addText([run("Boundary (measured T1):", { color: C.accent4, fontSize: 14, breakLine: true }),
		run("T(0,t) = a", { fontFace: MATH }), { text: "0", options: { subscript: true, fontFace: MATH } }, run(" + B", { fontFace: MATH }),
		{ text: "0", options: { subscript: true, fontFace: MATH } }, run(" cos(ωt + φ", { fontFace: MATH }),
		{ text: "0", options: { subscript: true, fontFace: MATH } }, run(")", { fontFace: MATH })],
		{ x: 0.6, y: 1.6, w: 5.6, h: 0.85, isTextBox: true, margin: 0, valign: "top", fontSize: 19, color: C.text1, paraSpaceAfter: 4 });
	s.addText([run("Settled solution (wave part):", { color: C.accent4, fontSize: 14, breakLine: true }),
		run("B", { fontFace: MATH }), { text: "0", options: { subscript: true, fontFace: MATH } }, run(" e", { fontFace: MATH }),
		{ text: "−qx", options: { superscript: true, fontFace: MATH } }, run(" cos(ωt − q′x + φ", { fontFace: MATH }),
		{ text: "0", options: { subscript: true, fontFace: MATH } }, run(")", { fontFace: MATH, breakLine: true }),
		run("with  q + iq′ = √((ν + iω)/κ)", { fontFace: MATH })],
		{ x: 0.6, y: 2.6, w: 5.6, h: 1.35, isTextBox: true, margin: 0, valign: "top", fontSize: 19, color: C.text1, paraSpaceAfter: 4 });
	s.addText([run("The mean follows the finite-rod profile", { breakLine: true }),
		run("cosh[m(L − x)] / cosh(mL),  with m² = ν/κ", { fontFace: MATH })], { x: 0.6, y: 4.05, w: 5.6, h: 0.7, isTextBox: true, margin: 0, valign: "top", fontSize: 14, color: C.accent4 });
	card(s, 0.6, 5.0, 5.6, 1.3, { fill: C.accent1, transparency: 88, line: C.accent1, name: "key relations" });
	s.addText([run("q² − q′² = ν/κ    and    2qq′ = ω/κ", { fontFace: MATH, fontSize: 21, bold: true, color: C.accent1, breakLine: true }),
		run("Measure the two slopes q and q′ → solve for κ and ν")],
		{ x: 0.8, y: 5.0, w: 5.2, h: 1.3, isTextBox: true, margin: 0, valign: "middle", fontSize: 15, color: C.text1, paraSpaceAfter: 8 });
	s.addImage({ path: FIG("wave_theory_300s.png"), x: 6.45, y: 1.55, w: 6.35, h: 4.66,
		altText: "Model temperatures at the five sensor positions for a 300 s drive: the swing shrinks and the peaks arrive later along the rod" });
	s.addNotes([
		"KYLE · 0:50 — what the equation predicts (then hand over to Muhammad)",
		"- Drive x = 0 with a sinusoid. The settled answer: a wave whose amplitude falls as e^(−qx) and whose phase slips by q′x.",
		"- Plot: model at 300 s. T6 (201 mm) swings ~15× less than T1 and peaks ~2 min later.",
		"- q and q′ come from κ and ν; inverting: q² − q′² = ν/κ, 2qq′ = ω/κ. So two measured slopes give both properties.",
		"- HAND-OFF: 'Muhammad will show how we measured q and q′.'",
	].join("\n"));
}

// ---------- 6. data: per-sensor fits ----------
pres.addSection({ title: "3 Data to q and q′" });
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "3 Data to q and q′" });
	s.addText("Each sensor's settled cycles give one amplitude B and one phase φ", { placeholder: "title" });
	tracker(s, 3);
	s.addImage({ path: FIG("sensor_fits_300s.png"), x: 0.5, y: 1.5, w: 7.7, h: 4.99,
		altText: "Measured temperatures at the five rod sensors (dots) with sinusoid fits (lines) for two cycles of the 300 s run" });
	stepRow(s, 8.55, 1.65, 4.25, 1, "Drive five periods until settled",
		run("100, 200, 300, 400 and 500 s. Settled when every channel's cycle-to-cycle change stays below 6× its measured scatter"),
		{ h: 1.45 });
	stepRow(s, 8.55, 3.15, 4.25, 2, "Fit the next 5 settled cycles",
		[run("every sensor: T = a + d·t + B cos(ωt + φ)", { fontFace: MATH })], { h: 1.1 });
	stepRow(s, 8.55, 4.35, 4.25, 3, "Read off B and φ",
		run("at 300 s, B falls from 8.67 °C at T1 to 0.68 °C at T6, and T6 peaks 119 s after T1"), { h: 1.3 });
	s.addNotes([
		"MUHAMMAD · 0:50 — from raw records to amplitude and phase",
		"- Five runs, one per period. We wait until the cycles stop changing (settling test on all six channels), then keep 5 cycles.",
		"- Each sensor gets one fit: mean, slow drift, and one sinusoid → amplitude B and phase φ.",
		"- Plot (300 s): dots are data, lines are fits; the swing shrinks and the peaks arrive later along the rod.",
	].join("\n"));
}

// ---------- 7. data: spatial fits -> q, q' ----------
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "3 Data to q and q′" });
	s.addText("ln B and the phase lag are straight lines in x: their slopes are q and q′", { placeholder: "title" });
	tracker(s, 3);
	s.addImage({ path: FIG("spatial_fits.png"), x: 0.5, y: 1.5, w: 8.0, h: 4.7,
		altText: "Amplitude (log scale) and phase lag versus position at the five periods, with straight-line fits" });
	const d = JSON.parse(fs.readFileSync(path.join(REPO, "data/module_08/stage6_spatial_fits_results.json"), "utf8"));
	const head = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
	const rows = [[head("Period"), { text: [run("q (m"), sup("−1"), run(")")], options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
		{ text: [run("q′ (m"), sup("−1"), run(")")], options: { bold: true, color: C.background1, fill: { color: C.text2 } } }]];
	d.periods.forEach((p, i) => rows.push([`${p.period.toFixed(0)} s`, `${p.q.toFixed(2)} ± ${p.uq.toFixed(2)}`,
		`${p.qp.toFixed(2)} ± ${p.uqp.toFixed(2)}`].map((t) => ({ text: t, options: { fill: { color: i % 2 ? C.background1 : C.background2 } } }))));
	s.addTable(rows, { x: 8.85, y: 1.6, w: 3.95, colW: [1.05, 1.45, 1.45], rowH: 0.4, fontSize: 14, color: C.text1,
		align: "center", valign: "middle", margin: 0.04, border: { type: "solid", pt: 0.5, color: "D5DCE1" } });
	s.addText([run("Open symbols: ", { bold: true }), run("sensors near the insulated tip are left out wherever the tip would change B by more than 5 % or φ by more than 0.05 rad")],
		{ x: 8.85, y: 4.2, w: 3.95, h: 1.0, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.text1 });
	s.addText([run("Uncertainty: ", { bold: true }), run("slope standard error plus ±0.5 mm sensor positions, by Monte Carlo")],
		{ x: 8.85, y: 5.3, w: 3.95, h: 0.7, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.text1 });
	s.addNotes([
		"MUHAMMAD · 1:00 — the two slopes",
		"- Plot B on a log scale against position: a straight line, slope −q. Phase lag against position: a straight line, slope q′.",
		"- Shorter periods (dark) decay faster and lag more, exactly as the model says.",
		"- Near the free tip the reflected wave bends the lines, so we drop sensors where that correction is large (open circles).",
		"- Table: q and q′ for each period with uncertainties.",
	].join("\n"));
}

// ---------- 8. k and h ----------
pres.addSection({ title: "4 k and h" });
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "4 k and h" });
	s.addText("The two slopes give k = 166 ± 6 W/(m·K) and h = 19.3 ± 1.5 W/(m²·K)", { placeholder: "title" });
	tracker(s, 4);
	const fbox = (x, y, w, h, runs, opts = {}) => {
		card(s, x, y, w, h, opts);
		s.addText(runs, { x: x + 0.08, y, w: w - 0.16, h, isTextBox: true, margin: 0, align: "center", valign: "middle",
			fontSize: opts.fontSize || 18, color: opts.color || C.text1 });
	};
	fbox(0.6, 2.55, 2.3, 1.5, [run("measured", { fontSize: 13, color: C.accent4, breakLine: true }),
		run("q, q′", { fontFace: MATH, bold: true, breakLine: true }), run("ω = 2π/τ", { fontFace: MATH })], { name: "inputs" });
	fbox(3.55, 1.75, 2.35, 0.95, [run("κ = ω / (2qq′)", { fontFace: MATH })], { name: "kappa" });
	fbox(3.55, 3.85, 2.35, 0.95, [run("ν = κ(q² − q′²)", { fontFace: MATH })], { name: "nu" });
	fbox(6.5, 1.75, 1.65, 0.95, [run("k = κρc", { fontFace: MATH, bold: true })],
		{ fill: C.accent1, transparency: 88, line: C.accent1, color: C.accent1, name: "k" });
	fbox(6.5, 3.85, 1.65, 0.95, [run("h = νρc·d/4", { fontFace: MATH, bold: true })],
		{ fill: C.accent1, transparency: 88, line: C.accent1, color: C.accent1, name: "h", fontSize: 17 });
	arrow(s, 2.95, 2.25, 0.55, 0.65, { flipV: true, name: "to kappa" });
	arrow(s, 2.95, 3.65, 0.55, 0.65, { name: "to nu" });
	arrow(s, 4.72, 2.75, 0, 1.05, { name: "kappa feeds nu" });
	arrow(s, 5.95, 2.22, 0.5, 0, { name: "to k" });
	arrow(s, 5.95, 4.32, 0.5, 0, { name: "to h" });
	card(s, 0.6, 5.15, 7.55, 1.05, { name: "material inputs" });
	s.addText([run("ρ = 2700 kg/m³, c = 896 J/(kg·K)", { bold: true }), run(" (MatWeb, 6061-T6) · d = 12.705 mm · "),
		run("uncertainties by Monte Carlo, 200 000 draws")],
		{ x: 0.75, y: 5.15, w: 7.25, h: 1.05, isTextBox: true, margin: 0, valign: "middle", fontSize: 14, color: C.text1 });
	s.addText("Final values: weighted mean of 200–500 s. The 100 s run is listed but left out (its κ is 3.5σ above the rest).",
		{ x: 0.6, y: 6.3, w: 7.55, h: 0.6, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.accent4 });
	const H = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
	const tbl = [[H("Period"), H("k (W/(m·K))"), { text: [run("h (W/(m"), sup("2"), run("·K))")], options: { bold: true, color: C.background1, fill: { color: C.text2 } } }]];
	[["100 s", "179 ± 5", "30.6 ± 8.1"], ["200 s", "168 ± 4", "20.7 ± 2.6"], ["300 s", "164 ± 4", "17.2 ± 2.5"],
		["400 s", "159 ± 6", "19.1 ± 3.3"], ["500 s", "167 ± 5", "19.7 ± 1.8"]].forEach((r, i) =>
		tbl.push(r.map((t) => ({ text: t, options: { fill: { color: i % 2 ? C.background1 : C.background2 }, color: i === 0 ? C.accent4 : C.text1,
			italic: i === 0 } }))));
	tbl.push(["Final", "166 ± 6", "19.3 ± 1.5"].map((t) => ({ text: t, options: { bold: true, color: C.accent1,
		fill: { color: C.background1 }, border: [{ type: "solid", pt: 1.5, color: THEME.colors.accent1 }, { type: "none" },
			{ type: "solid", pt: 1.5, color: THEME.colors.accent1 }, { type: "none" }] } })));
	s.addTable(tbl, { x: 8.55, y: 1.75, w: 4.25, colW: [1.05, 1.5, 1.7], rowH: 0.45, fontSize: 14, color: C.text1,
		align: "center", valign: "middle", margin: 0.04, border: { type: "solid", pt: 0.5, color: "D5DCE1" } });
	s.addText("6061-T6 accepted k: 150–170 W/(m·K)", { x: 8.55, y: 5.15, w: 4.25, h: 0.4, isTextBox: true, margin: 0,
		fontSize: 14, color: C.accent4, align: "center" });
	s.addNotes([
		"MUHAMMAD · 1:00 — from slopes to material properties",
		"- κ = ω/(2qq′), ν = κ(q² − q′²): straight from matching the wave to the heat equation.",
		"- k = κρc and h = νρc·d/4, with handbook ρ and c for 6061-T6.",
		"- Per period: k 159-168 at 200-500 s; 100 s is an outlier, so the final value combines 200-500 s.",
		"- Result: k = 166 ± 6 W/(m·K), h = 19.3 ± 1.5 W/(m²·K).",
	].join("\n"));
}

// ---------- 9. credibility: k ----------
pres.addSection({ title: "5 Credibility" });
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "5 Credibility" });
	s.addText("k is credible: it matches 6061-T6, and the model reproduces the measured waves", { placeholder: "title" });
	tracker(s, 5);
	s.addImage({ path: FIG("overlay_300s.png"), x: 0.5, y: 1.5, w: 7.3, h: 4.89,
		altText: "Oscillating part of T1, T3 and T6 at 300 s: measured versus the model driven by the measured T1" });
	s.addText([run("166 ± 6", { fontSize: 50, bold: true, color: C.accent1 }), run("  W/(m·K)", { fontSize: 18, color: C.text1 })],
		{ x: 8.2, y: 1.45, w: 4.6, h: 0.95, isTextBox: true, margin: 0, valign: "middle" });
	s.addText("accepted for 6061-T6: 150–170 W/(m·K) (MatWeb 167)", { x: 8.2, y: 2.4, w: 4.6, h: 0.4, isTextBox: true,
		margin: 0, fontSize: 14, color: C.accent4 });
	const checks = [
		[C.accent5, [run("Same k at every period from 200 to 500 s: between 159 and 168 W/(m·K)")]],
		[C.accent5, [run("Driven by the measured T1, the model predicts the downstream swings within 1–13 % and the phases within 0.03 rad")]],
		[C.accent5, [run("1-D rod: Biot number 3.7 × 10"), sup("−4"), run("; phase steps between sensors < π, so no unwrapping ambiguity")]],
		[C.accent6, [run("Caveat: 100 s gives 179 ± 5. Its decay length (47 mm) is the shortest, so it is the most sensitive to position errors")]],
	];
	let y = 3.0;
	checks.forEach(([col, body], i) => {
		s.addShape(S.OVAL, { x: 8.2, y: y + 0.07, w: 0.2, h: 0.2, fill: { color: col }, line: { color: col }, objectName: `check ${i + 1}` });
		s.addText(body, { x: 8.55, y, w: 4.25, h: 0.85, isTextBox: true, margin: 0, valign: "top", fontSize: 14, color: C.text1 });
		y += 0.88;
	});
	s.addNotes([
		"MUHAMMAD · 0:55 — why we trust k",
		"- Inside the accepted 6061-T6 range; nothing was tuned to get there.",
		"- Consistent across 200-500 s.",
		"- Plot: give the model only the measured T1; it predicts T3 and T6 (dashed) almost exactly.",
		"- 1-D assumption holds (tiny Biot number). 100 s is the one outlier, explained by its short decay length.",
	].join("\n"));
}

// ---------- 10. credibility: h ----------
{
	const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "5 Credibility" });
	s.addText("h is only an upper estimate: the semi-infinite model inflates it", { placeholder: "title" });
	tracker(s, 5);
	// Range chart drawn with shapes: h from 0 to 25 W/(m^2 K).
	const ax0 = 3.75, ax1 = 7.85, hx = (v) => ax0 + (ax1 - ax0) * v / 25, base = 5.5;
	[0, 5, 10, 15, 20, 25].forEach((v) => {
		s.addShape(S.LINE, { x: hx(v), y: 1.75, w: 0, h: base - 1.75, line: { color: "E1E6EA", width: 0.75 }, objectName: `grid ${v}` });
		s.addText(String(v), { x: hx(v) - 0.3, y: base + 0.05, w: 0.6, h: 0.3, isTextBox: true, margin: 0, align: "center",
			fontSize: 12, color: C.accent4 });
	});
	s.addShape(S.LINE, { x: ax0, y: base, w: ax1 - ax0, h: 0, line: { color: C.accent4, width: 1 }, objectName: "h axis" });
	s.addText([run("h (W/(m"), sup("2"), run("·K))")], { x: ax0, y: base + 0.35, w: ax1 - ax0, h: 0.3, isTextBox: true, margin: 0,
		align: "center", fontSize: 13, color: C.accent4 });
	const rows = [
		["Expected: natural convection + radiation", 6.5, 11, "6.5–11", C.accent4],
		["Steady mean profile (Module 8)", 12.8, 12.8, "12.8", C.accent2],
		["Finite insulated-tip fit of the wave", 11.8, 16.0, "12–16", C.accent2],
		["Semi-infinite fit (our reported value)", 17.8, 20.8, "19.3 ± 1.5", C.accent1],
	];
	rows.forEach(([label, lo, hi, txt, col], i) => {
		const yc = 2.15 + i * 0.9;
		s.addText(label, { x: 0.6, y: yc - 0.3, w: 3.0, h: 0.6, isTextBox: true, margin: 0, align: "right", valign: "middle",
			fontSize: 14, color: C.text1 });
		if (hi > lo) {
			s.addShape(S.ROUNDED_RECTANGLE, { x: hx(lo), y: yc - 0.14, w: hx(hi) - hx(lo), h: 0.28, rectRadius: 0.14,
				fill: { color: col, transparency: 15 }, line: { color: col }, objectName: `range ${i + 1}` });
		} else {
			s.addShape(S.OVAL, { x: hx(lo) - 0.13, y: yc - 0.13, w: 0.26, h: 0.26, fill: { color: col }, line: { color: col },
				objectName: `point ${i + 1}` });
		}
		if (i === 3) s.addShape(S.OVAL, { x: hx(19.3) - 0.07, y: yc - 0.07, w: 0.14, h: 0.14, fill: { color: "FFFFFF" },
			line: { color: "FFFFFF" }, objectName: "reported value" });
		s.addText(txt, { x: hx(hi) + (hi > lo ? 0.1 : 0.22), y: yc - 0.2, w: 1.15, h: 0.4, isTextBox: true, margin: 0, valign: "middle",
			fontSize: 13, bold: true, color: col });
	});
	s.addText("Measured downstream means sit 0.6–1.5 °C above the model: the same heat-loss mismatch",
		{ x: 0.6, y: 6.4, w: 7.4, h: 0.45, isTextBox: true, margin: 0, valign: "top", fontSize: 13, color: C.accent4 });
	s.addText("Why it comes out high", { x: 8.55, y: 1.6, w: 4.25, h: 0.45, isTextBox: true, margin: 0, fontSize: 18,
		bold: true, color: C.text1 });
	stepRow(s, 8.55, 2.2, 4.25, 1, "Small difference of big numbers",
		[run("ν = κ(q² − q′²): tip corrections of 3–4 % in the slopes move ν by 20–30 %")], { h: 1.3 });
	stepRow(s, 8.55, 3.6, 4.25, 2, "Finite-rod refit lowers it",
		[run("fitting the finite insulated tip gives h of about 12 to 16 W/(m"), sup("2"), run("·K), while k moves ≤ 5 %")], { h: 1.3 });
	stepRow(s, 8.55, 5.0, 4.25, 3, "The wave sees the hot end",
		[run("it samples the first ~100 mm, beside the warm TEC and heat sink, where side losses are likely larger")], { h: 1.4 });
	s.addNotes([
		"MUHAMMAD · 0:55 — what limits h",
		"- Expected still-air convection plus radiation: about 6.5-11. The steady profile gives 12.8. Our wave value is 19.3.",
		"- ν depends on q² − q′², a small difference: small tip effects in the slopes swing it a lot.",
		"- Refitting with the finite (insulated-tip) model drops h to 12-16 without moving k.",
		"- The wave also only probes the warm end of the rod. So h is an effective upper estimate; k is unaffected.",
	].join("\n"));
}

// ---------- 11. conclusion and next steps ----------
{
	const s = pres.addSlide({ masterName: "CLOSING_DARK", sectionTitle: "5 Credibility" });
	s.addText("What we found, and what we would do next", { placeholder: "title" });
	s.addText([run("k = 166 ± 6 W/(m·K)", { fontSize: 34, bold: true, color: HEAT_BRIGHT, breakLine: true }),
		run("credible: inside the 6061-T6 range and stable across periods", { fontSize: 15, color: ICE })],
		{ x: 0.6, y: 1.7, w: 5.6, h: 1.3, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 6 });
	s.addText([run("h = 19.3 ± 1.5 W/(m", { fontSize: 34, bold: true, color: HEAT_BRIGHT }),
		{ text: "2", options: { superscript: true, fontSize: 34, bold: true, color: HEAT_BRIGHT } },
		run("·K)", { fontSize: 34, bold: true, color: HEAT_BRIGHT, breakLine: true }),
		run("an upper estimate; a finite-rod fit gives about 12–16", { fontSize: 15, color: ICE })],
		{ x: 0.6, y: 3.3, w: 5.6, h: 1.3, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 6 });
	s.addText("Next", { x: 6.9, y: 1.65, w: 5.9, h: 0.45, isTextBox: true, margin: 0, fontSize: 20, bold: true, color: "FFFFFF" });
	const nexts = [
		"Make the finite insulated-tip model the primary fit, for both the mean and the wave",
		"Take one steady 40 °C run with room temperature measured beside the rod, to compare h from the mean and from the wave",
		"Remove the 0.2 °C jumps shared by all channels (common ground or 5 V reference)",
	];
	nexts.forEach((t, i) => {
		const y = 2.25 + i * 1.15;
		s.addShape(S.OVAL, { x: 6.9, y: y + 0.02, w: 0.42, h: 0.42, fill: { color: C.accent1 }, line: { color: C.accent1 },
			objectName: `next ${i + 1}` });
		s.addText(String(i + 1), { x: 6.9, y: y + 0.02, w: 0.42, h: 0.42, isTextBox: true, margin: 0, align: "center",
			valign: "middle", fontSize: 15, bold: true, color: "FFFFFF" });
		s.addText(t, { x: 7.5, y, w: 5.3, h: 1.0, isTextBox: true, margin: 0, valign: "top", fontSize: 16, color: "FFFFFF" });
	});
	s.addText(`Data, code and figures: github.com/hasanm720/Module1 · branch mainv2 · commit ${COMMIT}`,
		{ x: 0.6, y: 6.6, w: 12.2, h: 0.4, isTextBox: true, margin: 0, fontSize: 13, color: ICE });
	s.addNotes([
		"MUHAMMAD · 0:25 — wrap up (stop at 10:00)",
		"- k: credible. h: upper estimate, most of the excess explained by the semi-infinite model.",
		"- Next: finite-rod fits as the default; one steady run to pin h; fix the shared electrical jumps.",
		"- 'Thank you — happy to take questions.'",
	].join("\n"));
}

(async () => {
	await pres.writeFile({ fileName: out });
	const { applyTheme } = require(path.join(process.env.PPTX_SKILL || "", "scripts/apply_theme.js"));
	await applyTheme(out, THEME);
	console.log(`wrote ${out}`);
})();
