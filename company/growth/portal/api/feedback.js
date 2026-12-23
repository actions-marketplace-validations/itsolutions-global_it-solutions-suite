/**
 * Vercel Serverless Function: /api/feedback
 * Receives anonymous user-raised feedback and automated parser health alerts.
 * Persists permanently to private Vercel Blob storage when BLOB_READ_WRITE_TOKEN is set.
 * Strictly adheres to Zero-Telemetry confidentiality pledge (never logs documents or secrets).
 */

import { randomBytes } from 'node:crypto';
import { put } from '@vercel/blob';

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  try {
    const data = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const now = new Date();
    const iso = now.toISOString();

    const event = {
      received_at: iso,
      type: String(data.type || 'unknown').slice(0, 64),
      tool: String(data.tool || 'general').slice(0, 120),
      sentiment: data.sentiment ? String(data.sentiment).slice(0, 32) : null,
      category: data.category ? String(data.category).slice(0, 64) : null,
      comment: data.comment ? String(data.comment).slice(0, 1000) : null,
      findings_count: data.findings_count !== undefined ? Number(data.findings_count) : null,
      text_length: data.text_length !== undefined ? Number(data.text_length) : null,
      error_message: (data.message || data.reason) ? String(data.message || data.reason).slice(0, 500) : null,
      url: data.url ? String(data.url).split('#')[0].slice(0, 300) : null
    };

    console.log('[USER_FEEDBACK_EVENT]', JSON.stringify(event));

    let persisted = false;
    if (process.env.BLOB_READ_WRITE_TOKEN) {
      try {
        const day = iso.slice(0, 10);
        const tsSlug = iso.replace(/[:.]/g, '-');
        const rand = randomBytes(4).toString('hex');
        const key = `feedback/${day}/${tsSlug}-${rand}.json`;
        await put(key, JSON.stringify(event), {
          access: 'private',
          contentType: 'application/json',
          addRandomSuffix: false
        });
        persisted = true;
      } catch (storageErr) {
        console.error('[FEEDBACK_BLOB_ERR]', storageErr && storageErr.message ? storageErr.message : storageErr);
      }
    }

    return res.status(200).json({ status: 'ok', received: true, persisted });
  } catch (err) {
    console.error('Error handling feedback:', err);
    return res.status(500).json({ error: 'Internal error processing feedback' });
  }
}
