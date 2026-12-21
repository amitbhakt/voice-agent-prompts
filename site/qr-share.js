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
  { platform = "markdown", platformLabel = "Plain Prompt", fillVars = true, varValues = {}, defaultVarValues = {}, platformValues = {} } = {},
) {
  const params = new URLSearchParams();
  const summaryParts = [];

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

  if (!params.has("p") && !params.has("f") && !params.has("v") && !params.has("c")) {
    return null;
  }

  const result = {
    kind: "state",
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
