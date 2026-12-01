const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const OUT = path.resolve("SmartBuy-AI-Project-Overview.pptx");
const BUILD = "/tmp/smartbuy-pptx-build";
const E = 914400;
const emu = (n) => Math.round(n * E);
const C = {
  navy: "101B2D", navy2: "17263B", ink: "18263A", muted: "68778B",
  paper: "F5F7FA", white: "FFFFFF", teal: "18B6A4", tealDark: "087E77",
  mint: "DDF5F0", gold: "F2B84B", goldBg: "FFF2D4",
  coral: "F07863", coralBg: "FDE8E3", blue: "5B8DEF",
  blueBg: "E7EEFF", line: "DCE3EB", pale: "C8D5E4",
};
const slides = [];

function esc(s) {
  return String(s).replace(/[&<>"]/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;",
  })[c]);
}

function spXml(id, o) {
  const { x, y, w, h, fill, line, round, text, size = 14, color = C.ink,
    bold = false, align = "l", valign = "ctr", margin = 0.12, italic = false } = o;
  const geom = round ? "roundRect" : "rect";
  const solidFill = fill
    ? `<a:solidFill><a:srgbClr val="${fill}"/></a:solidFill>`
    : "<a:noFill/>";
  const lineXml = line
    ? `<a:ln w="9525"><a:solidFill><a:srgbClr val="${line}"/></a:solidFill></a:ln>`
    : "<a:ln><a:noFill/></a:ln>";
  let tx = "";
  if (text !== undefined) {
    const paras = String(text).split("\n").map((lineText) =>
      `<a:p><a:pPr algn="${align}"/><a:r><a:rPr lang="en-US" sz="${size * 100}" b="${bold ? 1 : 0}" i="${italic ? 1 : 0}"><a:solidFill><a:srgbClr val="${color}"/></a:solidFill><a:latin typeface="Aptos"/></a:rPr><a:t xml:space="preserve">${esc(lineText)}</a:t></a:r><a:endParaRPr lang="en-US" sz="${size * 100}"/></a:p>`
    ).join("");
    tx = `<p:txBody><a:bodyPr wrap="square" anchor="${valign}" lIns="${emu(margin)}" rIns="${emu(margin)}" tIns="${emu(margin)}" bIns="${emu(margin)}"><a:spAutoFit/></a:bodyPr><a:lstStyle/>${paras}</p:txBody>`;
  }
  return `<p:sp><p:nvSpPr><p:cNvPr id="${id}" name="Shape ${id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="${emu(x)}" y="${emu(y)}"/><a:ext cx="${emu(w)}" cy="${emu(h)}"/></a:xfrm><a:prstGeom prst="${geom}"><a:avLst/></a:prstGeom>${solidFill}${lineXml}</p:spPr>${tx}</p:sp>`;
}

function addSlide({ title, kicker, dark = false, cover = false }) {
  const s = { shapes: [], dark, cover };
  slides.push(s);
  s.addText = (text, x, y, w, h, opts = {}) => s.shapes.push({
    x, y, w, h, text, fill: null, ...opts,
  });
  s.addRect = (x, y, w, h, fill, opts = {}) => s.shapes.push({
    x, y, w, h, fill, ...opts,
  });
  if (!cover) {
    s.addText(kicker.toUpperCase(), 0.62, 0.35, 7.5, 0.25, { size: 10, color: C.teal, bold: true });
    s.addText(title, 0.62, 0.75, 12, 0.63, {
      size: 27, color: dark ? C.white : C.ink, bold: true,
    });
  }
  return s;
}

function footer(s, n) {
  s.addRect(0.62, 7.08, 12.1, 0.012, s.dark ? "304057" : C.line);
  s.addText("SMARTBUY AI  /  PROJECT OVERVIEW", 0.62, 7.13, 5, 0.2, {
    size: 8, color: s.dark ? "A9B7C9" : C.muted, bold: true,
  });
  s.addText(String(n).padStart(2, "0"), 12.12, 7.1, 0.55, 0.22, {
    size: 10, color: s.dark ? "A9B7C9" : C.muted, bold: true, align: "r",
  });
}

function label(s, text, x, y, w, fill = C.mint, fg = C.tealDark) {
  s.addRect(x, y, w, 0.32, fill, { round: true });
  s.addText(text.toUpperCase(), x + 0.04, y + 0.025, w - 0.08, 0.25, {
    size: 9, color: fg, bold: true, align: "ctr",
  });
}

function card(s, x, y, w, h, title, body, accent = C.teal, opts = {}) {
  s.addRect(x, y, w, h, opts.fill || C.white, { round: true });
  s.addRect(x, y + 0.17, 0.055, h - 0.34, accent);
  if (opts.tag) {
    label(s, opts.tag, x + 0.24, y + 0.2, 1.55, opts.tagFill || C.mint, accent);
  }
  const hy = opts.tag ? y + 0.66 : y + 0.26;
  s.addText(title, x + 0.24, hy, w - 0.48, 0.42, { size: 15, bold: true });
  s.addText(body, x + 0.24, hy + 0.48, w - 0.48, h - (hy - y) - 0.52, {
    size: 11, color: C.muted, valign: "t",
  });
}

// 1 — Cover
{
  const s = addSlide({ cover: true });
  s.addRect(0, 0, 13.333, 7.5, C.navy);
  s.addRect(9.4, -0.75, 4.7, 4.7, C.navy2, { round: true });
  s.addRect(10.2, 0.05, 3.1, 3.1, "1C3447", { round: true });
  s.addRect(10.95, 0.8, 1.6, 1.6, C.teal, { round: true });
  label(s, "PROJECT OVERVIEW", 0.82, 0.78, 1.9, "20364A", "7AE2D4");
  s.addText("SmartBuy AI", 0.82, 1.55, 8.6, 0.95, { size: 40, color: C.white, bold: true });
  s.addText("A purchasing research concierge\nfor Pakistan", 0.84, 2.7, 7.6, 1.08, {
    size: 25, color: C.pale, bold: true,
  });
  s.addRect(0.84, 4.08, 3.1, 0.04, C.teal);
  s.addText("Agentic research • budget-aware comparison • human-led purchase",
    0.84, 4.36, 8.7, 0.5, { size: 14, color: "DDE7F2" });
  s.addText("Built with Google ADK, Gemini, MCP and Streamlit",
    0.84, 6.35, 8.3, 0.32, { size: 12, color: "9BACBF" });
  s.addText("DEMO DATA ONLY  /  NO LIVE RETAILER INVENTORY",
    0.84, 6.78, 7.5, 0.25, { size: 9, color: C.gold, bold: true });
  s.addText("01", 12, 7.05, 0.5, 0.22, { size: 10, color: "9BACBF", bold: true, align: "r" });
}

// 2 — Product proposition
{
  const s = addSlide({ title: "Make product research feel less overwhelming", kicker: "01 / The product" });
  s.addText("A shopper describes the need in plain language. SmartBuy organizes the research into a budget-aware recommendation.",
    0.7, 1.55, 11.9, 0.55, { size: 15, color: C.muted });
  const steps = [
    ["01", "Tell us what you need", "Category, intended use and a maximum budget in PKR.", C.teal, C.mint],
    ["02", "Research the catalogue", "Search demo products and retrieve comparable product facts.", C.blue, C.blueBg],
    ["03", "Check the budget", "Separate in-budget options from products above the ceiling.", C.gold, C.goldBg],
    ["04", "Explain trade-offs", "Summarize why an option may fit—without inventing product claims.", C.coral, C.coralBg],
  ];
  steps.forEach(([n, h, b, a, bg], i) => {
    const x = 0.72 + i * 3.12;
    s.addRect(x, 2.55, 2.76, 2.48, C.white, { round: true });
    s.addRect(x + 0.22, 2.83, 0.49, 0.49, bg, { round: true });
    s.addText(n, x + 0.22, 2.92, 0.49, 0.2, { size: 10, color: a, bold: true, align: "ctr" });
    s.addText(h, x + 0.22, 3.56, 2.32, 0.62, { size: 14, bold: true });
    s.addText(b, x + 0.22, 4.27, 2.32, 0.55, { size: 10, color: C.muted, valign: "t" });
    if (i < 3) s.addRect(x + 2.82, 3.78, 0.2, 0.025, "AAB7C5");
  });
  s.addRect(0.72, 5.52, 11.88, 0.86, C.navy, { round: true });
  s.addText("DESIGNED FOR", 0.98, 5.83, 1.25, 0.2, { size: 9, color: "8FA4BA", bold: true });
  s.addText("People comparing everyday products against a clear budget—starting with a transparent demo catalogue.",
    2.3, 5.73, 9.95, 0.42, { size: 12, color: C.white, bold: true });
}

// 3 — Shopper journey
{
  const s = addSlide({ title: "From a request to a grounded recommendation", kicker: "02 / Sample journey" });
  s.addRect(0.72, 1.62, 4.05, 4.86, C.navy, { round: true });
  label(s, "SHOPPER PROMPT", 1, 1.92, 1.7, "20364A", "7AE2D4");
  s.addText("“Find a laptop under\nPKR 150,000 for\nprogramming and\nuniversity work.”",
    1, 2.56, 3.5, 1.86, { size: 22, color: C.white, bold: true });
  s.addText("PLAIN LANGUAGE  /  USE CASE  /  PKR LIMIT", 1.02, 5.9, 3.5, 0.25,
    { size: 9, color: "9BACBF", bold: true });
  s.addText("Illustrative demo result", 5.3, 1.9, 6.7, 0.3,
    { size: 13, color: C.muted, bold: true });
  s.addRect(5.3, 2.4, 6.98, 2.16, C.white, { round: true });
  label(s, "WITHIN BUDGET", 5.63, 2.68, 1.7);
  s.addText("StudyBook 14 (DEMO)", 5.63, 3.2, 4.4, 0.38, { size: 19, bold: true });
  s.addText("PKR 135,000", 5.63, 3.75, 2.4, 0.44, { size: 21, color: C.tealDark, bold: true });
  s.addText("14” display  •  16 GB RAM  •  512 GB SSD", 8.15, 3.82, 3.9, 0.3,
    { size: 10, color: C.muted });
  s.addRect(5.3, 4.84, 6.98, 0.9, C.goldBg, { round: true });
  s.addText("GROUNDING NOTE", 5.63, 5.13, 1.6, 0.2, { size: 9, color: "8C6415", bold: true });
  s.addText("Fictional sample product and price—not a live store listing.",
    7.35, 5.05, 4.55, 0.4, { size: 11, color: "6E5B36" });
  s.addText("The included catalogue also supports phone and headphone comparisons.",
    5.32, 5.99, 6.8, 0.35, { size: 11, color: C.muted });
}

// 4 — Architecture
{
  const s = addSlide({ title: "A small, tool-grounded multi-agent architecture", kicker: "03 / System design" });
  s.addRect(0.65, 2.52, 2.05, 1.34, C.blueBg, { round: true });
  s.addText("STREAMLIT", 0.87, 2.78, 1.62, 0.24, { size: 11, color: C.blue, bold: true, align: "ctr" });
  s.addText("Chat UI\nconversation state", 0.86, 3.14, 1.62, 0.53, { size: 11, bold: true, align: "ctr" });
  s.addRect(2.74, 3.18, 0.38, 0.025, "9AABBC");
  s.addRect(3.2, 2.16, 3.02, 2.04, C.navy, { round: true });
  label(s, "COORDINATOR", 3.56, 2.4, 1.45, "20364A", "7AE2D4");
  s.addText("Google ADK + Gemini", 3.46, 2.96, 2.5, 0.32, { size: 14, color: C.white, bold: true, align: "ctr" });
  s.addText("Delegates research, budget\nand recommendation tasks", 3.47, 3.42, 2.5, 0.52,
    { size: 10, color: "B9C9D9", align: "ctr" });
  s.addRect(6.26, 3.18, 0.4, 0.025, "9AABBC");
  [
    ["Research agent", "MCP product tools", C.teal],
    ["Budget agent", "PKR ceiling check", C.gold],
    ["Recommendation agent", "Evidence-based trade-offs", C.coral],
  ].forEach(([h, b, a], i) => {
    const y = 1.85 + i * 1.1;
    s.addRect(6.75, y, 2.38, 0.9, C.white, { round: true });
    s.addRect(6.96, y + 0.22, 0.42, 0.42, a, { round: true });
    s.addText(h, 7.5, y + 0.12, 1.48, 0.26, { size: 10, bold: true });
    s.addText(b, 7.5, y + 0.47, 1.48, 0.24, { size: 8, color: C.muted });
    s.addRect(9.18, y + 0.44, 0.42, 0.025, "9AABBC");
  });
  s.addRect(9.68, 2.5, 2.83, 1.42, C.mint, { round: true });
  s.addText("FASTMCP SERVER", 9.96, 2.78, 2.25, 0.23, { size: 10, color: C.tealDark, bold: true, align: "ctr" });
  s.addText("find • details • compare", 9.96, 3.22, 2.25, 0.3, { size: 11, bold: true, align: "ctr" });
  s.addRect(11.08, 3.97, 0.025, 0.4, "9AABBC");
  s.addRect(9.68, 4.42, 2.83, 0.95, C.white, { round: true });
  s.addText("DEMO CATALOGUE", 9.96, 4.61, 2.25, 0.2, { size: 9, color: C.muted, bold: true, align: "ctr" });
  s.addText("4 fictional products • PKR", 9.96, 4.95, 2.25, 0.2, { size: 9, bold: true, align: "ctr" });
  s.addRect(0.78, 5.58, 8.2, 0.77, "E9EEF4", { round: true });
  s.addText("SESSION LAYER", 1.03, 5.84, 1.3, 0.2, { size: 9, color: C.muted, bold: true });
  s.addText("ADK Runner + InMemorySessionService • per-browser session ID",
    2.45, 5.78, 6.25, 0.32, { size: 10, bold: true });
}

// 5 — Agent roles
{
  const s = addSlide({ title: "Each agent has a deliberately narrow job", kicker: "04 / Agent collaboration" });
  const roles = [
    ["01", "Coordinator", "Understands the request, delegates work, and presents the result.",
      "Does not invent facts or claim live store coverage.", C.teal, C.mint],
    ["02", "Product research", "Uses MCP tools to search products, retrieve details, and compare IDs.",
      "Uses fictional catalogue data only.", C.blue, C.blueBg],
    ["03", "Budget", "Checks returned demo prices against the shopper’s PKR ceiling.",
      "No invented discounts or financing.", "B98220", C.goldBg],
    ["04", "Recommendation", "Explains trade-offs using supplied product details.",
      "No fabricated reviews, availability, ratings or warranty.", C.coral, C.coralBg],
  ];
  roles.forEach(([n, h, b, guard, a, bg], i) => {
    const x = 0.72 + (i % 2) * 6.06, y = 1.68 + Math.floor(i / 2) * 2.22;
    s.addRect(x, y, 5.68, 1.84, C.white, { round: true });
    s.addRect(x + 0.28, y + 0.27, 0.52, 0.52, bg, { round: true });
    s.addText(n, x + 0.28, y + 0.42, 0.52, 0.2, { size: 9, color: a, bold: true, align: "ctr" });
    s.addText(h, x + 1.02, y + 0.23, 4.25, 0.35, { size: 16, bold: true });
    s.addText(b, x + 1.02, y + 0.68, 4.3, 0.4, { size: 10, color: C.muted, valign: "t" });
    s.addRect(x + 1.02, y + 1.21, 4.22, 0.012, C.line);
    s.addText("GUARDRAIL", x + 1.02, y + 1.33, 0.9, 0.18, { size: 8, color: a, bold: true });
    s.addText(guard, x + 2, y + 1.27, 3.25, 0.33, { size: 8, color: C.muted });
  });
  s.addRect(0.72, 6.23, 11.74, 0.43, C.navy, { round: true });
  s.addText("MCP TOOL CONTRACT", 0.96, 6.35, 1.7, 0.18, { size: 8, color: "7AE2D4", bold: true });
  s.addText("find_products  /  product_details  /  compare_product_ids",
    2.78, 6.31, 8.9, 0.22, { size: 10, color: C.white, bold: true });
}

// 6 — Implementation
{
  const s = addSlide({ title: "Built for a lightweight, local-first demo", kicker: "05 / Implementation" });
  const layers = [
    ["USER EXPERIENCE", "Streamlit", "Chat input • message history • clear conversation", C.blue, C.blueBg],
    ["ORCHESTRATION", "Google ADK + Gemini", "Coordinator and specialist agents • hosted model", C.teal, C.mint],
    ["TOOL BRIDGE", "MCP + FastMCP", "Tool discovery over stdio • isolated catalogue functions", "B98220", C.goldBg],
    ["DATA", "Python demo catalogue", "Small in-memory product list • PKR • no live feeds", C.coral, C.coralBg],
  ];
  layers.forEach(([tag, name, desc, a, bg], i) => {
    const y = 1.65 + i * 1.08;
    label(s, tag, 0.85, y + 0.1, 1.55, bg, a);
    s.addRect(2.62, y, 5.18, 0.82, C.white, { round: true });
    s.addText(name, 2.91, y + 0.13, 2.15, 0.29, { size: 13, bold: true });
    s.addText(desc, 5.05, y + 0.14, 2.5, 0.45, { size: 8, color: C.muted });
    if (i < 3) s.addRect(5.19, y + 0.84, 0.025, 0.21, "AAB7C5");
  });
  s.addRect(8.32, 1.78, 4.02, 3.85, C.navy, { round: true });
  s.addText("A request travels through", 8.68, 2.12, 3.25, 0.4, { size: 16, color: C.white, bold: true });
  [
    "Streamlit accepts a prompt.",
    "ADK Runner opens/resumes a session.",
    "Coordinator delegates to agents.",
    "Research agent calls MCP tools.",
    "The response returns to the chat.",
  ].forEach((line, i) => {
    const y = 2.78 + i * 0.48;
    s.addRect(8.7, y, 0.26, 0.26, i < 4 ? C.teal : C.gold, { round: true });
    s.addText(line, 9.13, y - 0.01, 2.85, 0.3, { size: 9, color: "D7E2EE", bold: i === 4 });
  });
  s.addRect(0.85, 6.14, 11.5, 0.52, C.goldBg, { round: true });
  s.addText("Run locally with uv • requires GOOGLE_API_KEY • Gemini requests use the account’s AI Studio quota",
    1.08, 6.3, 11, 0.2, { size: 9, color: "6E5B36", bold: true, align: "ctr" });
}

// 7 — Boundaries
{
  const s = addSlide({ title: "Trust comes from being clear about what is—and is not—real",
    kicker: "06 / Current boundaries", dark: true });
  const panels = [
    { x: 0.72, tag: "IN SCOPE TODAY", tagFill: "20364A", tagColor: "7AE2D4",
      title: "A transparent research demo", accent: C.teal,
      bullets: [
        "Fictional product names and prices test the workflow.",
        "Recommendations only; no order placement or payment.",
        "API key loaded from local .env configuration.",
        "Claims constrained to available catalogue facts.",
      ] },
    { x: 6.72, tag: "NOT YET IMPLEMENTED", tagFill: "3D2B26", tagColor: "FFD08A",
      title: "Live commerce capabilities", accent: C.gold,
      bullets: [
        "No retailer API, live listing or inventory connection.",
        "No live prices, product URLs or availability checks.",
        "No purchase execution, account or payment flow.",
        "Future integrations need permitted sources and freshness checks.",
      ] },
  ];
  panels.forEach((p) => {
    s.addRect(p.x, 1.68, 5.7, 4.72, C.navy2, { round: true });
    label(s, p.tag, p.x + 0.27, 1.96, p.tag.includes("NOT") ? 2 : 1.64, p.tagFill, p.tagColor);
    s.addText(p.title, p.x + 0.27, 2.5, 5.0, 0.42, { size: 17, color: C.white, bold: true });
    p.bullets.forEach((b, i) => {
      const y = 3.14 + i * 0.69;
      s.addRect(p.x + 0.29, y + 0.06, 0.13, 0.13, p.accent, { round: true });
      s.addText(b, p.x + 0.57, y, 4.75, 0.48, { size: 11, color: "CFD9E5", valign: "t" });
    });
  });
  s.addText("Keep the human in control: verify any real-world product and purchase separately through authorized channels.",
    0.98, 6.63, 11.4, 0.28, { size: 10, color: "A9B7C9", italic: true });
}

// 8 — Roadmap
{
  const s = addSlide({ title: "A practical roadmap: add trust before adding scale", kicker: "07 / Next steps" });
  const items = [
    ["01", "Connect one permitted source", "Choose an official API or explicitly authorized provider.", C.teal, C.mint],
    ["02", "Normalize and verify listings", "Retain source, URL, retrieval time, price and availability.", C.blue, C.blueBg],
    ["03", "Test hard data cases", "Cover stale/missing prices, duplicates and currency handling.", "B98220", C.goldBg],
    ["04", "Improve agent quality", "Add structured results, evaluations and policy callbacks.", C.coral, C.coralBg],
  ];
  items.forEach(([n, h, b, a, bg], i) => {
    const x = 0.78 + i * 3.08;
    s.addRect(x, 1.92, 2.68, 2.62, C.white, { round: true });
    s.addRect(x + 0.25, 2.2, 0.5, 0.5, bg, { round: true });
    s.addText(n, x + 0.25, 2.34, 0.5, 0.2, { size: 10, color: a, bold: true, align: "ctr" });
    s.addText(h, x + 0.25, 2.91, 2.2, 0.7, { size: 14, bold: true });
    s.addText(b, x + 0.25, 3.78, 2.18, 0.52, { size: 9, color: C.muted, valign: "t" });
    if (i < 3) s.addRect(x + 2.73, 3.19, 0.22, 0.025, "AAB7C5");
  });
  s.addRect(0.78, 4.97, 11.85, 1.12, C.navy, { round: true });
  s.addText("ADD ONLY WHEN NEEDED", 1.08, 5.29, 2.05, 0.2, { size: 9, color: "7AE2D4", bold: true });
  s.addText("Parallel research when multiple sources exist • A2A when separately deployed agents are justified",
    3.22, 5.2, 8.95, 0.48, { size: 11, color: C.white, bold: true });
  s.addText("Prove the core research flow before expanding the architecture.",
    0.83, 6.37, 11.7, 0.28, { size: 11, color: C.muted, italic: true });
}

// 9 — Closing
{
  const s = addSlide({ cover: true });
  s.addRect(0, 0, 13.333, 7.5, C.navy);
  s.addRect(9.2, 1.0, 3.25, 3.25, "183349", { round: true });
  s.addRect(9.82, 1.62, 2.0, 2.0, C.teal, { round: true });
  label(s, "SMARTBUY AI", 0.82, 0.83, 1.55, "20364A", "7AE2D4");
  s.addText("Research first.\nRecommend clearly.\nKeep people in control.",
    0.82, 1.7, 7.8, 2.42, { size: 30, color: C.white, bold: true });
  s.addText("A grounded foundation for product discovery—currently using fictional demo data, with live sources as a deliberate next step.",
    0.86, 4.52, 7.5, 0.84, { size: 14, color: C.pale });
  s.addRect(0.86, 5.77, 2.9, 0.04, C.teal);
  s.addText("SMARTBUY AI  /  GOOGLE ADK + GEMINI + MCP + STREAMLIT",
    0.86, 6.29, 8.3, 0.28, { size: 10, color: "9BACBF", bold: true });
  s.addText("09", 12, 7.05, 0.5, 0.22, { size: 10, color: "9BACBF", bold: true, align: "r" });
}

function slideXml(s, index) {
  const bg = s.dark || s.cover ? C.navy : C.paper;
  const shapes = s.shapes.map((o, i) => spXml(i + 2, o)).join("");
  return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="${bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>
<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>${shapes}
</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>`;
}

function write(rel, data) {
  const dest = path.join(BUILD, rel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, data);
}

fs.rmSync(BUILD, { recursive: true, force: true });
fs.mkdirSync(BUILD, { recursive: true });
const slideOverrides = slides.map((_, i) =>
  `<Override PartName="/ppt/slides/slide${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>`
).join("");
write("[Content_Types].xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
${slideOverrides}</Types>`);
write("_rels/.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>`);
write("ppt/presentation.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
<p:sldIdLst>${slides.map((_, i) => `<p:sldId id="${256 + i}" r:id="rId${i + 2}"/>`).join("")}</p:sldIdLst>
<p:sldSz cx="${emu(13.333)}" cy="${emu(7.5)}" type="wide"/><p:notesSz cx="6858000" cy="9144000"/>
<p:defaultTextStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr></p:defaultTextStyle>
</p:presentation>`);
write("ppt/_rels/presentation.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>
${slides.map((_, i) => `<Relationship Id="rId${i + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide${i + 1}.xml"/>`).join("")}
</Relationships>`);
const tree = `<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree>`;
write("ppt/slideMasters/slideMaster1.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
<p:cSld>${tree}</p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
<p:sldLayoutIdLst><p:sldLayoutId id="1" r:id="rId1"/></p:sldLayoutIdLst>
<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>`);
write("ppt/slideMasters/_rels/slideMaster1.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>`);
write("ppt/slideLayouts/slideLayout1.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1"><p:cSld name="Blank">${tree}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>`);
write("ppt/slideLayouts/_rels/slideLayout1.xml.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>`);
write("ppt/theme/theme1.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="SmartBuy">
<a:themeElements><a:clrScheme name="SmartBuy"><a:dk1><a:srgbClr val="${C.navy}"/></a:dk1><a:lt1><a:srgbClr val="${C.white}"/></a:lt1><a:dk2><a:srgbClr val="${C.ink}"/></a:dk2><a:lt2><a:srgbClr val="${C.paper}"/></a:lt2>
${[C.teal,C.blue,C.gold,C.coral,"7A6BD6","697B91"].map((c,i)=>`<a:accent${i+1}><a:srgbClr val="${c}"/></a:accent${i+1}>`).join("")}<a:hlink><a:srgbClr val="${C.blue}"/></a:hlink><a:folHlink><a:srgbClr val="${C.coral}"/></a:folHlink></a:clrScheme>
<a:fontScheme name="SmartBuy"><a:majorFont><a:latin typeface="Aptos Display"/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/></a:minorFont></a:fontScheme>
<a:fmtScheme name="SmartBuy"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>
</a:themeElements></a:theme>`);
slides.forEach((s, i) => {
  write(`ppt/slides/slide${i + 1}.xml`, slideXml(s, i + 1));
  write(`ppt/slides/_rels/slide${i + 1}.xml.rels`, `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/></Relationships>`);
});
try { fs.unlinkSync(OUT); } catch (e) { if (e.code !== "ENOENT") throw e; }
execFileSync("zip", ["-q", "-r", OUT, "."], { cwd: BUILD });
console.log(`Created ${OUT} (${fs.statSync(OUT).size.toLocaleString()} bytes, ${slides.length} slides)`);
