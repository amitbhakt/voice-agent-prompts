// Ampixa-style client-side QR sharing helper for voice-agent-prompts.
// All customization state and optional offline payloads live in the URL #fragment,
// so nothing private is sent to any server.
import QRCode from "./vendor/qrcode.js";

// QR Version 40-L byte-mode ceiling.
export const QR_MAX_BYTES = 2953;
// Below this threshold, Error Correction "H" (30% recovery) keeps a centered
// platform badge reliably scannable on every phone camera.
const EC_H_THRESHOLD_BYTES = 1050;
// Below this threshold without a badge, Error Correction "M" handles mild glare.
const EC_M_THRESHOLD_BYTES = 850;
const MAX_OFFLINE_DECOMPRESSED_BYTES = 256 * 1024;

export const PLATFORM_QR_META = {
  markdown: { code: "M", label: "Plain Prompt", color: "#334155" },
  dograh: { code: "D", label: "Dograh", color: "#0d9488" },
  vapi: { code: "V", label: "Vapi", color: "#5b3df5" },
  retell: { code: "R", label: "Retell AI", color: "#e11d48" },
  livekit: { code: "L", label: "LiveKit", color: "#0284c7" },
  pipecat: { code: "P", label: "Pipecat", color: "#ea580c" },
};

export function getPlatformQrMeta(platformKey) {
  return PLATFORM_QR_META[platformKey] || PLATFORM_QR_META.markdown;
}

const textEncoder = new TextEncoder();
const textDecoder = new TextDecoder();

export function utf8ByteLength(str) {
  return textEncoder.encode(str).length;
}

export function bytesToBase64Url(bytes) {
  let bin = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    bin += String.fromCharCode(...bytes.subarray(i, i + chunk));
  }
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

export function base64UrlToBytes(input) {
  const normalized = String(input).replace(/-/g, "+").replace(/_/g, "/");
  const pad = normalized.length % 4 ? "=".repeat(4 - (normalized.length % 4)) : "";
  const bin = atob(normalized + pad);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i += 1) {
    bytes[i] = bin.charCodeAt(i);
  }
  return bytes;
}

function encodeJsonB64(obj) {
  return bytesToBase64Url(textEncoder.encode(JSON.stringify(obj)));
}

function decodeJsonB64(raw) {
  const parsed = JSON.parse(textDecoder.decode(base64UrlToBytes(raw)));
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
    throw new Error("Invalid fragment object");
  }
  const clean = Object.create(null);
  for (const [k, v] of Object.entries(parsed)) {
    if (typeof k === "string" && typeof v === "string") {
      clean[k] = v;
    }
  }
  return clean;
}

export function supportsDeflate() {
  return typeof CompressionStream === "function" && typeof DecompressionStream === "function";
}

export async function deflateRawBytes(inputBytes) {
  const stream = new Blob([inputBytes]).stream().pipeThrough(new CompressionStream("deflate-raw"));
  const buf = await new Response(stream).arrayBuffer();
  return new Uint8Array(buf);
}

export async function inflateRawBytes(inputBytes, maxBytes = MAX_OFFLINE_DECOMPRESSED_BYTES) {
  const stream = new Blob([inputBytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
  const reader = stream.getReader();
  const chunks = [];
  let total = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.byteLength;
    if (total > maxBytes) {
      await reader.cancel();
      throw new Error("Decoded payload exceeds safety limit");
    }
    chunks.push(value);
  }
  const out = new Uint8Array(total);
  let offset = 0;
  for (const c of chunks) {
    out.set(c, offset);
    offset += c.byteLength;
  }
  return out;
}

export function buildSmartQrUrl(
  promptUrl,
  { platform = "markdown", platformLabel = "Plain Prompt", fillVars = true, varValues = {}, defaultVarValues = {}, platformValues = {}, shared = false, sharedBy = "" } = {},
) {
  const params = new URLSearchParams();
  const summaryParts = [];

  // s=1 marks a link sent through Share, so the receiver gets the welcome
  // banner; b= carries the sharer's optional first name.
  if (shared) params.set("s", "1");
  const by = String(sharedBy || "").trim().slice(0, 40);
  if (shared && by) params.set("b", by);

  if (platform && platform !== "markdown") {
    params.set("p", platform);
    summaryParts.push(`${platformLabel} tab`);
  }

  if (!fillVars) {
    params.set("f", "0");
    summaryParts.push("{{placeholders}} kept");
  }

  const varDiff = {};
  let varCount = 0;
  for (const [key, val] of Object.entries(varValues)) {
    const strVal = String(val ?? "");
    const defVal = String(defaultVarValues[key] ?? "");
    if (strVal !== defVal) {
      varDiff[key] = strVal;
      varCount += 1;
    }
  }
  if (varCount > 0) {
    params.set("v", encodeJsonB64(varDiff));
    summaryParts.push(`${varCount} custom variable${varCount === 1 ? "" : "s"}`);
  }

  const cfgDiff = {};
  let cfgCount = 0;
  for (const [key, val] of Object.entries(platformValues)) {
    const trimmed = String(val ?? "").trim();
    if (trimmed) {
      cfgDiff[key] = trimmed;
      cfgCount += 1;
    }
  }
  if (cfgCount > 0) {
    params.set("c", encodeJsonB64(cfgDiff));
    summaryParts.push(`${cfgCount} platform setting${cfgCount === 1 ? "" : "s"}`);
  }

  const hash = params.toString();
  const url = hash ? `${promptUrl}#${hash}` : promptUrl;
  const byteLength = utf8ByteLength(url);

  return {
    url,
    byteLength,
    maxBytes: QR_MAX_BYTES,
    fits: byteLength <= QR_MAX_BYTES,
    hasCustomizations: Boolean(hash),
    summaryParts,
  };
}

export function minifyIfJson(text, filename = "") {
  if (!String(filename).toLowerCase().endsWith(".json")) return text;
  try {
    return JSON.stringify(JSON.parse(text));
  } catch {
    return text;
  }
}

export async function buildOfflineQrUrl(siteRootUrl, { text, filename = "prompt.txt", title = "" } = {}) {
  const compact = minifyIfJson(String(text ?? ""), filename);
  const rawBytes = textEncoder.encode(compact);

  if (!supportsDeflate()) {
    return {
      url: "",
      supported: false,
      rawBytes: rawBytes.length,
      compressedBytes: 0,
      byteLength: 0,
      maxBytes: QR_MAX_BYTES,
      fits: false,
    };
  }

  const compressed = await deflateRawBytes(rawBytes);
  const encoded = bytesToBase64Url(compressed);
  const params = new URLSearchParams();
  params.set("z", encoded);
  if (filename) params.set("n", filename);
  if (title) params.set("t", title.slice(0, 60));

  const cleanRoot = siteRootUrl.split("#")[0].split("?")[0];
  const url = `${cleanRoot}#${params.toString()}`;
  const byteLength = utf8ByteLength(url);

  return {
    url,
    supported: true,
    rawBytes: rawBytes.length,
    compressedBytes: compressed.length,
    byteLength,
    maxBytes: QR_MAX_BYTES,
    fits: byteLength <= QR_MAX_BYTES,
  };
}

export async function decodeOfflinePayload(compressedB64) {
  const compressed = base64UrlToBytes(compressedB64);
  const raw = await inflateRawBytes(compressed);
  return textDecoder.decode(raw);
}

export function parseShareFragment(hash) {
  const raw = String(hash || "").replace(/^#/, "");
  if (!raw || raw.startsWith("agent/")) return null;

  const params = new URLSearchParams(raw);
  if (params.has("z")) {
    return {
      kind: "offline",
      compressed: params.get("z") || "",
      filename: params.get("n") || "prompt.txt",
      title: params.get("t") || "Shared Voice Prompt",
    };
  }

  if (!["p", "f", "v", "c", "s", "b"].some((k) => params.has(k))) {
    return null;
  }

  const result = {
    kind: "state",
    shared: params.get("s") === "1",
    sharedBy: (params.get("b") || "").trim().slice(0, 40),
    platform: params.get("p") || null,
    fillVars: params.has("f") ? params.get("f") !== "0" : null,
    vars: null,
    platformValues: null,
  };

  if (params.has("v")) {
    try {
      result.vars = decodeJsonB64(params.get("v"));
    } catch {
      result.vars = null;
    }
  }
  if (params.has("c")) {
    try {
      result.platformValues = decodeJsonB64(params.get("c"));
    } catch {
      result.platformValues = null;
    }
  }
  return result;
}

export function pickErrorCorrectionLevel(text, hasBadge = false) {
  const bytes = utf8ByteLength(text);
  if (hasBadge && bytes <= EC_H_THRESHOLD_BYTES) return "H";
  return bytes <= EC_M_THRESHOLD_BYTES ? "M" : "L";
}

function escapeXml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function injectSvgCenterBadge(svg, badge) {
  const viewBoxMatch = svg.match(/viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"/);
  if (!viewBoxMatch) return svg;
  const size = Number(viewBoxMatch[1]);
  const boxSize = size * 0.21;
  const haloPad = size * 0.032;
  const x = (size - boxSize) / 2;
  const y = (size - boxSize) / 2;
  const cx = size / 2;
  const cy = size / 2;
  const outerR = boxSize * 0.28;
  const innerR = boxSize * 0.22;
  const fontSize = (boxSize * 0.62).toFixed(2);
  const overlay =
    `<rect x="${(x - haloPad).toFixed(2)}" y="${(y - haloPad).toFixed(2)}" ` +
    `width="${(boxSize + haloPad * 2).toFixed(2)}" height="${(boxSize + haloPad * 2).toFixed(2)}" ` +
    `rx="${outerR.toFixed(2)}" fill="#ffffff"/>` +
    `<rect x="${x.toFixed(2)}" y="${y.toFixed(2)}" ` +
    `width="${boxSize.toFixed(2)}" height="${boxSize.toFixed(2)}" ` +
    `rx="${innerR.toFixed(2)}" fill="${escapeXml(badge.color)}"/>` +
    `<text x="${cx.toFixed(2)}" y="${cy.toFixed(2)}" ` +
    `fill="#ffffff" font-family="Inter, system-ui, -apple-system, sans-serif" ` +
    `font-size="${fontSize}" font-weight="800" text-anchor="middle" dominant-baseline="central">` +
    `${escapeXml(badge.code)}</text>`;
  return svg.replace("</svg>", `${overlay}</svg>`);
}

export async function renderQrSvg(text, { margin = 2, badge = null } = {}) {
  const canShowBadge = Boolean(badge && utf8ByteLength(text) <= EC_H_THRESHOLD_BYTES);
  const svg = await QRCode.toString(text, {
    type: "svg",
    errorCorrectionLevel: pickErrorCorrectionLevel(text, canShowBadge),
    margin,
    color: { dark: "#0b0d14", light: "#ffffff" },
  });
  return canShowBadge ? injectSvgCenterBadge(svg, badge) : svg;
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

export async function renderQrPngBlob(text, { title = "", subtitle = "", badge = null } = {}) {
  const canShowBadge = Boolean(badge && utf8ByteLength(text) <= EC_H_THRESHOLD_BYTES);
  const qrCanvas = document.createElement("canvas");
  const size = 640;
  await QRCode.toCanvas(qrCanvas, text, {
    width: size,
    margin: 3,
    errorCorrectionLevel: pickErrorCorrectionLevel(text, canShowBadge),
    color: { dark: "#0b0d14", light: "#ffffff" },
  });

  if (canShowBadge) {
    const qctx = qrCanvas.getContext("2d");
    const boxSize = Math.round(size * 0.19);
    const haloPad = Math.round(size * 0.025);
    const x = Math.round((size - boxSize) / 2);
    const y = Math.round((size - boxSize) / 2);
    qctx.fillStyle = "#ffffff";
    drawRoundedRect(qctx, x - haloPad, y - haloPad, boxSize + haloPad * 2, boxSize + haloPad * 2, Math.round(boxSize * 0.28));
    qctx.fill();
    qctx.fillStyle = badge.color;
    drawRoundedRect(qctx, x, y, boxSize, boxSize, Math.round(boxSize * 0.22));
    qctx.fill();
    qctx.fillStyle = "#ffffff";
    qctx.font = `800 ${Math.round(boxSize * 0.6)}px Inter, system-ui, -apple-system, sans-serif`;
    qctx.textAlign = "center";
    qctx.textBaseline = "middle";
    qctx.fillText(badge.code, size / 2, size / 2 + 2);
  }

  const pad = 40;
  const accentBarH = badge ? 10 : 0;
  const headerH = title || subtitle ? 96 : 0;
  const footerH = 38;
  const out = document.createElement("canvas");
  out.width = size + pad * 2;
  out.height = accentBarH + size + pad * 2 + headerH + footerH;
  const ctx = out.getContext("2d");

  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, out.width, out.height);

  if (badge) {
    ctx.fillStyle = badge.color;
    ctx.fillRect(0, 0, out.width, accentBarH);
  }

  let y = accentBarH + pad;
  if (title || subtitle) {
    ctx.textAlign = "center";
    ctx.textBaseline = "alphabetic";
    ctx.fillStyle = "#0b0d14";
    if (title) {
      ctx.font = "700 28px system-ui, -apple-system, sans-serif";
      const clippedTitle = title.length > 42 ? `${title.slice(0, 41)}…` : title;
      ctx.fillText(clippedTitle, out.width / 2, y + 34);
    }
    if (subtitle) {
      ctx.fillStyle = badge ? badge.color : "#4b5563";
      ctx.font = "600 21px system-ui, -apple-system, sans-serif";
      ctx.fillText(subtitle, out.width / 2, y + 70);
    }
    y += headerH;
  }

  ctx.drawImage(qrCanvas, pad, y);

  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.fillStyle = "#6b7280";
  ctx.font = "500 18px system-ui, -apple-system, sans-serif";
  ctx.fillText("voiceaiprompts.pages.dev", out.width / 2, out.height - 22);

  const blob = await new Promise((resolve) => out.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("Failed to generate PNG");
  return blob;
}

export async function downloadQrPng(text, { filename = "voice-prompt-qr.png", title = "", subtitle = "", badge = null } = {}) {
  const blob = await renderQrPngBlob(text, { title, subtitle, badge });
  const blobUrl = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = blobUrl;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(blobUrl), 1000);
}

export function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  return `${(bytes / 1024).toFixed(1)} KB`;
}

// --- Share card ---------------------------------------------------------------

// Variables that hold a person rather than the business the agent works for.
const PERSON_NAME_VARS = /^(agent|customer|lead|caller|owner|referee|respondent|supporter|applicant|contact|patient|student|user|employee|candidate|guest|member|driver|rep|tenant|parent|donor|buyer|seller|host)_name$/;

// The variable holding the business name, e.g. clinic_name or company_name.
export function businessNameVar(variables = []) {
  const names = variables.map((v) => v.name);
  return (
    names.find((n) => /^(company|business|brand|organization|org)_name$/.test(n)) ||
    names.find((n) => n.endsWith("_name") && !PERSON_NAME_VARS.test(n)) ||
    null
  );
}

// Past this size the QR gets too dense to scan from a phone photo of a screen,
// so the card falls back to the plain prompt link.
export const CARD_QR_MAX_BYTES = 900;

function wrapLines(ctx, text, maxWidth, maxLines) {
  const words = String(text).split(/\s+/).filter(Boolean);
  const lines = [];
  let line = "";
  for (const word of words) {
    const next = line ? `${line} ${word}` : word;
    if (ctx.measureText(next).width <= maxWidth || !line) {
      line = next;
    } else {
      lines.push(line);
      line = word;
    }
  }
  if (line) lines.push(line);
  if (lines.length > maxLines) {
    const kept = lines.slice(0, maxLines);
    let last = kept[maxLines - 1];
    while (last && ctx.measureText(`${last}…`).width > maxWidth) last = last.slice(0, -1);
    kept[maxLines - 1] = `${last.trimEnd()}…`;
    return kept;
  }
  return lines;
}

const CARD_FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";

/**
 * A 1080x1350 picture card for chats and feeds: who it's for, what it is,
 * which platform, and a QR that opens the prompt with the sharer's details.
 */
export async function renderShareCardBlob(
  qrText,
  { title = "", business = "", platformLine = "", sharedBy = "", badge = null, siteLabel = "voiceaiprompts.pages.dev" } = {},
) {
  const W = 1080;
  const H = 1350;
  const out = document.createElement("canvas");
  out.width = W;
  out.height = H;
  const ctx = out.getContext("2d");

  const bg = ctx.createLinearGradient(0, 0, W, H);
  bg.addColorStop(0, "#0b0d14");
  bg.addColorStop(1, "#24195a");
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  const glow = ctx.createRadialGradient(W * 0.85, 120, 0, W * 0.85, 120, 520);
  glow.addColorStop(0, "rgba(124, 92, 255, 0.45)");
  glow.addColorStop(1, "rgba(124, 92, 255, 0)");
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, W, H);

  const left = 84;
  const maxW = W - left * 2;
  ctx.textBaseline = "alphabetic";
  ctx.textAlign = "left";

  // Brand row
  ctx.fillStyle = "#7c5cff";
  drawRoundedRect(ctx, left, 78, 44, 44, 12);
  ctx.fill();
  ctx.fillStyle = "#ffffff";
  ctx.font = `800 26px ${CARD_FONT}`;
  ctx.textAlign = "center";
  ctx.fillText("V", left + 22, 110);
  ctx.textAlign = "left";
  ctx.font = `700 30px ${CARD_FONT}`;
  ctx.fillText("Voice AI Prompts", left + 62, 110);
  ctx.fillStyle = "#b9a8ff";
  ctx.font = `700 24px ${CARD_FONT}`;
  ctx.textAlign = "right";
  ctx.fillText("FREE · OPEN SOURCE", W - left, 108);
  ctx.textAlign = "left";

  // Headline
  let y = 214;
  ctx.fillStyle = "#b9a8ff";
  ctx.font = `700 28px ${CARD_FONT}`;
  ctx.fillText(business ? "AI PHONE AGENT FOR" : "AI PHONE AGENT PROMPT", left, y);
  y += 22;
  ctx.fillStyle = "#ffffff";
  const headline = business || title;
  ctx.font = `800 72px ${CARD_FONT}`;
  for (const line of wrapLines(ctx, headline, maxW, 2)) {
    y += 82;
    ctx.fillText(line, left, y);
  }
  if (business && title) {
    ctx.fillStyle = "#c7cede";
    ctx.font = `500 36px ${CARD_FONT}`;
    for (const line of wrapLines(ctx, title, maxW, 2)) {
      y += 50;
      ctx.fillText(line, left, y);
    }
  }

  // Platform chip
  if (platformLine) {
    y += 40;
    ctx.font = `600 28px ${CARD_FONT}`;
    const chipW = Math.min(maxW, ctx.measureText(platformLine).width + 44 + (badge ? 46 : 0));
    ctx.fillStyle = "rgba(255, 255, 255, 0.1)";
    drawRoundedRect(ctx, left, y, chipW, 56, 28);
    ctx.fill();
    let tx = left + 22;
    if (badge) {
      ctx.fillStyle = badge.color;
      drawRoundedRect(ctx, left + 12, y + 10, 36, 36, 10);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = `800 22px ${CARD_FONT}`;
      ctx.textAlign = "center";
      ctx.fillText(badge.code, left + 30, y + 36);
      ctx.textAlign = "left";
      tx = left + 60;
    }
    ctx.fillStyle = "#ffffff";
    ctx.font = `600 28px ${CARD_FONT}`;
    ctx.fillText(platformLine, tx, y + 38);
  }

  // QR on a white tile, anchored to the bottom so long titles never overlap it.
  const tile = 520;
  const tileX = (W - tile) / 2;
  const tileY = H - 150 - tile - 70;
  ctx.fillStyle = "#ffffff";
  drawRoundedRect(ctx, tileX, tileY, tile, tile, 36);
  ctx.fill();
  const qrSize = tile - 56;
  const qrCanvas = document.createElement("canvas");
  const canShowBadge = Boolean(badge && utf8ByteLength(qrText) <= EC_H_THRESHOLD_BYTES);
  await QRCode.toCanvas(qrCanvas, qrText, {
    width: qrSize,
    margin: 1,
    errorCorrectionLevel: pickErrorCorrectionLevel(qrText, canShowBadge),
    color: { dark: "#0b0d14", light: "#ffffff" },
  });
  ctx.drawImage(qrCanvas, tileX + 28, tileY + 28, qrSize, qrSize);
  if (canShowBadge) {
    const box = Math.round(qrSize * 0.19);
    const cx = W / 2;
    const cy = tileY + tile / 2;
    ctx.fillStyle = "#ffffff";
    drawRoundedRect(ctx, cx - box / 2 - 12, cy - box / 2 - 12, box + 24, box + 24, box * 0.3);
    ctx.fill();
    ctx.fillStyle = badge.color;
    drawRoundedRect(ctx, cx - box / 2, cy - box / 2, box, box, box * 0.22);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = `800 ${Math.round(box * 0.6)}px ${CARD_FONT}`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(badge.code, cx, cy + 2);
    ctx.textBaseline = "alphabetic";
  }

  // Footer
  ctx.textAlign = "center";
  ctx.fillStyle = "#ffffff";
  ctx.font = `700 36px ${CARD_FONT}`;
  ctx.fillText("Scan to open it and make your own", W / 2, H - 140);
  ctx.fillStyle = "#98a2b3";
  ctx.font = `500 28px ${CARD_FONT}`;
  const by = String(sharedBy || "").trim();
  ctx.fillText(by ? `Shared by ${by.slice(0, 40)} · ${siteLabel}` : siteLabel, W / 2, H - 88);

  const blob = await new Promise((resolve) => out.toBlob(resolve, "image/png"));
  if (!blob) throw new Error("Failed to generate share card");
  return blob;
}
