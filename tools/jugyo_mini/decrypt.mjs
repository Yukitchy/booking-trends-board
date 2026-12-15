#!/usr/bin/env node
// AES-256-GCM 復号ヘルパー（mini server.py から呼ばれる）。
// stdin: 1行目 = 鍵(base64)、残り = iv(12byte)+暗号文+tag。stdout: 平文バイト列。
import { createDecipheriv } from "node:crypto";
const chunks = [];
for await (const c of process.stdin) chunks.push(c);
const buf = Buffer.concat(chunks);
const nl = buf.indexOf(0x0a);
const key = Buffer.from(buf.subarray(0, nl).toString("utf8"), "base64");
const data = buf.subarray(nl + 1);
const iv = data.subarray(0, 12);
const tag = data.subarray(data.length - 16);
const ct = data.subarray(12, data.length - 16);
const d = createDecipheriv("aes-256-gcm", key, iv);
d.setAuthTag(tag);
process.stdout.write(Buffer.concat([d.update(ct), d.final()]));
