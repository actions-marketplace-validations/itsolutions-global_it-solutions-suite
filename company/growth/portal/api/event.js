/**
 * Vercel Serverless Function: /api/event
 * Privacy-safe, zero-PII tool-run counter logging only pathname & action bucket.
 * Drops bot/automated traffic and never logs IPs, cookies, queries, or form data.
 */

const BOT_UA_RE = /bot|crawler|spider|headless|curl|wget|python-requests|lighthouse|pagespeed|slurp|bingpreview|facebookexternalhit|bytespider|gptbot|claudebot/i;
const VALID_TOOL_RE = /^\/[a-z0-9\-/]*$/i;
const VALID_ACTION_RE = /^[a-z0-9_\-]{1,32}$/i;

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

  const ua = String(req.headers['user-agent'] || '');
  if (BOT_UA_RE.test(ua)) {
    return res.status(204).end();
  }

  try {
    let raw = req.body;
    if (typeof raw === 'string') {
      raw = raw.trim() ? JSON.parse(raw) : {};
    }
    if (!raw || typeof raw !== 'object') {
      return res.status(204).end();
    }

    const rawTool = typeof raw.tool === 'string' ? raw.tool.trim().split('?')[0] : '/';
    const rawAction = typeof raw.action === 'string' ? raw.action.trim() : 'run';

    const tool = rawTool.length <= 80 && VALID_TOOL_RE.test(rawTool) ? rawTool.toLowerCase() : '/';
    const action = VALID_ACTION_RE.test(rawAction) ? rawAction.toLowerCase() : 'run';

    console.log('[TOOL_RUN_EVENT]', JSON.stringify({
      ts: new Date().toISOString(),
      tool,
      action
    }));

    return res.status(204).end();
  } catch (err) {
    return res.status(204).end();
  }
}
