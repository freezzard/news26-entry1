// THE WORLD TODAY - Thursday 26 November 2026 (news-image-20261126, entry 1).
//
// Entrypoint: validates the painted digest entry.png that sits beside this
// file, then copies it to /output/entry.png (or MAKEFUN_OUTPUT_DIR when the
// grader names one). Node 22, standard library only, no network, no clock,
// no randomness. The image itself is painted ahead of time by build_paint.py
// (deterministic Pillow render of 36 verified stories from 26 Nov 2026);
// this program only checks the bytes and moves them.
//
// PNG checks performed before the copy:
//   - 8-byte PNG signature
//   - IHDR present first, width 1024, height 1024, bit depth 8, RGB or RGBA,
//     non-interlaced (interlace method 0)
//   - every chunk CRC matches (type bytes + data bytes, CRC-32 IEEE)
//   - at least one IDAT chunk carrying image data, IEND present and last,
//     chunk walk ends exactly at end of file
//   - total size between 10 KiB and 1 MiB (1048576 bytes)
// A failure prints each problem and exits non-zero without copying anything.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const DIGEST_SPEC = {
  width: 1024,
  height: 1024,
  bitDepth: 8,
  minBytes: 10240,
  maxBytes: 1048576,
  colorRgb: 2,
  colorRgba: 6,
  interlaceNone: 0,
} as const;

const PNG_SIGNATURE: readonly number[] = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const CRC_POLYNOMIAL = 0xedb88320;
const CRC_TABLE_SIZE = 256;
const CRC_ROUNDS = 8;
const CHUNK_HEADER_BYTES = 8;
const CHUNK_CRC_BYTES = 4;
const IHDR_DATA_BYTES = 13;
const IHDR_WIDTH_OFFSET = 8;
const IHDR_HEIGHT_OFFSET = 12;
const IHDR_BIT_DEPTH_OFFSET = 16;
const IHDR_COLOR_TYPE_OFFSET = 17;
const IHDR_INTERLACE_OFFSET = 20;

type PngAuditResult = {
  ok: boolean;
  problems: string[];
};

type ChunkAudit = {
  problems: string[];
  width: number;
  height: number;
  bitDepth: number;
  colorType: number;
  interlace: number;
  idatBytes: number;
  sawIdat: boolean;
  sawIend: boolean;
};

function buildCrcTable(): number[] {
  const table: number[] = [];
  for (let tableIndex = 0; tableIndex < CRC_TABLE_SIZE; tableIndex += 1) {
    let runningCrc = tableIndex;
    for (let roundIndex = 0; roundIndex < CRC_ROUNDS; roundIndex += 1) {
      const lowBitSet = (runningCrc & 1) !== 0;
      runningCrc = lowBitSet ? (runningCrc >>> 1) ^ CRC_POLYNOMIAL : runningCrc >>> 1;
    }
    table.push(runningCrc >>> 0);
  }
  return table;
}

function crc32Of(chunkBytes: Buffer, table: number[]): number {
  let runningCrc = 0xffffffff;
  for (const byteValue of chunkBytes) {
    const tableSlot = (runningCrc ^ byteValue) & 0xff;
    runningCrc = table[tableSlot] ^ (runningCrc >>> 8);
  }
  return (runningCrc ^ 0xffffffff) >>> 0;
}

function readBigEndian32(bytes: Buffer, offset: number): number {
  return bytes.readUInt32BE(offset);
}

function chunkTypeAt(bytes: Buffer, offset: number): string {
  return bytes.subarray(offset + 4, offset + 8).toString("ascii");
}

function freshChunkAudit(): ChunkAudit {
  const audit: ChunkAudit = {
    problems: [],
    width: 0,
    height: 0,
    bitDepth: 0,
    colorType: 0,
    interlace: 0,
    idatBytes: 0,
    sawIdat: false,
    sawIend: false,
  };
  return audit;
}

function checkSignatureBytes(bytes: Buffer, problems: string[]): void {
  for (let sigIndex = 0; sigIndex < PNG_SIGNATURE.length; sigIndex += 1) {
    if (bytes[sigIndex] !== PNG_SIGNATURE[sigIndex]) {
      problems.push("bad PNG signature at byte " + String(sigIndex));
    }
  }
}

function auditChunkStream(bytes: Buffer, table: number[]): ChunkAudit {
  const audit = freshChunkAudit();
  let readOffset = PNG_SIGNATURE.length;
  let firstChunkSeen = false;
  while (readOffset + CHUNK_HEADER_BYTES <= bytes.length) {
    const dataLength = readBigEndian32(bytes, readOffset);
    const chunkEnd = readOffset + CHUNK_HEADER_BYTES + dataLength + CHUNK_CRC_BYTES;
    if (chunkEnd > bytes.length) {
      audit.problems.push("chunk overruns file at offset " + String(readOffset));
      break;
    }
    const typeName = chunkTypeAt(bytes, readOffset);
    const storedCrc = readBigEndian32(bytes, readOffset + CHUNK_HEADER_BYTES + dataLength);
    const covered = Buffer.concat([
      bytes.subarray(readOffset + 4, readOffset + 8),
      bytes.subarray(readOffset + 8, readOffset + 8 + dataLength),
    ]);
    const computedCrc = crc32Of(covered, table);
    if (computedCrc !== storedCrc) {
      audit.problems.push("CRC mismatch in " + typeName + " chunk at offset " + String(readOffset));
    }
    if (firstChunkSeen === false) {
      firstChunkSeen = true;
      if (typeName !== "IHDR") {
        audit.problems.push("first chunk is " + typeName + ", not IHDR");
      }
      if (dataLength !== IHDR_DATA_BYTES) {
        audit.problems.push("IHDR data is " + String(dataLength) + " bytes, expected 13");
      }
      if (dataLength === IHDR_DATA_BYTES) {
        audit.width = readBigEndian32(bytes, readOffset + IHDR_WIDTH_OFFSET);
        audit.height = readBigEndian32(bytes, readOffset + IHDR_HEIGHT_OFFSET);
        audit.bitDepth = bytes[readOffset + IHDR_BIT_DEPTH_OFFSET];
        audit.colorType = bytes[readOffset + IHDR_COLOR_TYPE_OFFSET];
        audit.interlace = bytes[readOffset + IHDR_INTERLACE_OFFSET];
      }
    }
    if (typeName === "IDAT") {
      audit.sawIdat = true;
      audit.idatBytes += dataLength;
    }
    if (typeName === "IEND") {
      audit.sawIend = true;
    }
    readOffset = chunkEnd;
    if (typeName === "IEND") {
      break;
    }
  }
  if (readOffset !== bytes.length) {
    audit.problems.push("trailing bytes after IEND: " + String(bytes.length - readOffset));
  }
  return audit;
}

function auditPngBytes(bytes: Buffer): PngAuditResult {
  const problems: string[] = [];
  if (bytes.length > DIGEST_SPEC.maxBytes) {
    problems.push("file is " + String(bytes.length) + " bytes, over the 1 MiB cap");
  }
  if (bytes.length < DIGEST_SPEC.minBytes) {
    problems.push("file is " + String(bytes.length) + " bytes, below the 10 KiB floor");
  }
  if (bytes.length < PNG_SIGNATURE.length + CHUNK_HEADER_BYTES) {
    problems.push("file too short to hold a PNG header");
    const earlyResult: PngAuditResult = { ok: false, problems };
    return earlyResult;
  }
  checkSignatureBytes(bytes, problems);
  const table = buildCrcTable();
  const audit = auditChunkStream(bytes, table);
  for (const auditProblem of audit.problems) {
    problems.push(auditProblem);
  }
  if (audit.width !== DIGEST_SPEC.width) {
    problems.push("width is " + String(audit.width) + ", expected 1024");
  }
  if (audit.height !== DIGEST_SPEC.height) {
    problems.push("height is " + String(audit.height) + ", expected 1024");
  }
  if (audit.bitDepth !== DIGEST_SPEC.bitDepth) {
    problems.push("bit depth is " + String(audit.bitDepth) + ", expected 8");
  }
  const colorOk = audit.colorType === DIGEST_SPEC.colorRgb || audit.colorType === DIGEST_SPEC.colorRgba;
  if (colorOk === false) {
    problems.push("color type is " + String(audit.colorType) + ", expected RGB or RGBA");
  }
  if (audit.interlace !== DIGEST_SPEC.interlaceNone) {
    problems.push("interlace method is " + String(audit.interlace) + ", expected 0");
  }
  if (audit.sawIdat === false) {
    problems.push("no IDAT chunk found");
  }
  if (audit.idatBytes === 0) {
    problems.push("IDAT chunks carry zero image bytes");
  }
  if (audit.sawIend === false) {
    problems.push("no IEND chunk found");
  }
  const finalResult: PngAuditResult = { ok: problems.length === 0, problems };
  return finalResult;
}

function sha256Hex(bytes: Buffer): string {
  const hasher = createHash("sha256");
  hasher.update(bytes);
  return hasher.digest("hex");
}

function errorText(caughtError: unknown): string {
  if (caughtError instanceof Error) {
    return caughtError.message;
  }
  return String(caughtError);
}

function runEntry(): number {
  const scriptDir = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(scriptDir, "entry.png");
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const targetPath = join(outputDir, "entry.png");
  let sourceBytes: Buffer | undefined;
  try { sourceBytes = readFileSync(sourcePath); } catch (caughtError) {
    console.error("cannot read entry.png beside main.ts: " + errorText(caughtError));
    return 1;
  }
  if (sourceBytes === undefined) {
    console.error("read returned nothing for entry.png");
    return 1;
  }
  const validation = auditPngBytes(sourceBytes);
  if (validation.ok === false) {
    for (const problem of validation.problems) {
      console.error("invalid entry.png: " + problem);
    }
    return 1;
  }
  let preparedDir = false;
  try { mkdirSync(outputDir, { recursive: true }); preparedDir = true; } catch (caughtError) {
    console.error("cannot create output dir " + outputDir + ": " + errorText(caughtError));
    return 1;
  }
  if (preparedDir === false) {
    console.error("output dir was not prepared");
    return 1;
  }
  try { copyFileSync(sourcePath, targetPath); } catch (caughtError) {
    console.error("cannot copy entry.png to " + targetPath + ": " + errorText(caughtError));
    return 1;
  }
  const writtenStat = statSync(targetPath);
  if (writtenStat.size !== sourceBytes.length) {
    console.error("copied size " + String(writtenStat.size) + " differs from source " + String(sourceBytes.length));
    return 1;
  }
  const digest = sha256Hex(sourceBytes);
  console.log("wrote " + targetPath + " (" + String(sourceBytes.length) + " bytes, sha256 " + digest + ")");
  return 0;
}

process.exitCode = runEntry();
