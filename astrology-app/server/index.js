const express = require('express');
const cors = require('cors');
const moment = require('moment-timezone');
const { getZodiacSign } = require('zodiac');
const crypto = require('crypto');
const dotenv = require('dotenv');
const { createClient } = require('redis');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

// Basic endpoint to test the server
app.get('/api/health', (req, res) => {
  res.json({ status: 'Server is running' });
});

// =============================
// Short-link sharing endpoints
// =============================

// Use Redis if available; otherwise fall back to in-memory Map
const VALID_SYSTEMS = new Set(['saju', 'ziwei', 'western']);
const FRONTEND_ORIGIN = process.env.FRONTEND_ORIGIN || 'http://localhost:3000';
const ADMIN_KEY = process.env.ADMIN_KEY || 'secret-key';

let redisClient = null;
let redisReady = false;
const SHARE_STORAGE = new Map();

async function initRedis() {
  try {
    const url = process.env.REDIS_URL;
    if (!url) return;
    redisClient = createClient({ url });
    redisClient.on('error', (err) => {
      console.error('Redis error:', err?.message || err);
    });
    await redisClient.connect();
    redisReady = true;
    console.log('Connected to Redis for share storage');
  } catch (err) {
    redisReady = false;
    console.warn('Redis not available, using in-memory share storage');
  }

// =============================
// Admin analytics endpoint
// =============================
app.get('/admin/stats', async (req, res) => {
  try {
    const key = req.headers['x-admin-key'];
    if (key !== ADMIN_KEY) {
      return res.status(401).json({ error: 'Unauthorized' });
    }
    const shares = await listAllShares();
    let total_links = 0;
    let total_views = 0;
    const systems = { saju: 0, ziwei: 0, western: 0 };
    for (const s of shares) {
      total_links += 1;
      total_views += parseInt(s.views || 0, 10);
      if (s.system && systems.hasOwnProperty(s.system)) systems[s.system] += 1;
    }
    return res.json({ total_links, total_views, systems });
  } catch (err) {
    console.error('Error computing admin stats:', err);
    return res.status(500).json({ error: 'Failed to get admin stats' });
  }
});

async function listAllShares() {
  // Returns an array of payloads [{system, birth_data, views, created_at, last_viewed}, ...]
  const items = [];
  if (redisReady && redisClient) {
    try {
      // Use scanIterator to avoid blocking
      for await (const key of redisClient.scanIterator({ MATCH: 'share:*' })) {
        // skip any aux keys if present
        if (!key.startsWith('share:')) continue;
        const raw = await redisClient.get(key);
        if (!raw) continue;
        try {
          const data = JSON.parse(raw);
          items.push(data);
        } catch (_) {}
      }
      return items;
    } catch (e) {
      console.warn('Redis scan failed, falling back to memory');
    }
  }
  // memory fallback
  for (const [id, entry] of SHARE_STORAGE.entries()) {
    if (Date.now() > entry.expiresAt) continue;
    items.push(entry.payload);
  }
  return items;
}
}
initRedis();

const SHARE_TTL_SECONDS = parseInt(process.env.SHARE_TTL_SECONDS || '604800', 10); // default 7 days

async function saveShareData(shareId, payload) {
  if (redisReady && redisClient) {
    try {
      await redisClient.setEx(`share:${shareId}`, SHARE_TTL_SECONDS, JSON.stringify(payload));
      return;
    } catch (e) {
      console.warn('Redis setEx failed, falling back to memory');
    }
  }
  SHARE_STORAGE.set(shareId, { payload, expiresAt: Date.now() + SHARE_TTL_SECONDS * 1000 });
}

async function getShareData(shareId) {
  if (redisReady && redisClient) {
    try {
      const raw = await redisClient.get(`share:${shareId}`);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch (e) {
      console.warn('Redis get failed, falling back to memory');
    }
  }
  const entry = SHARE_STORAGE.get(shareId);
  if (!entry) return null;
  if (Date.now() > entry.expiresAt) {
    SHARE_STORAGE.delete(shareId);
    return null;
  }
  return entry.payload;
}

app.post('/share/generate', async (req, res) => {
  try {
    const { system, birth_data } = req.body || {};
    if (!system || !VALID_SYSTEMS.has(system)) {
      return res.status(400).json({ error: 'Invalid or missing system. Use one of: saju, ziwei, western' });
    }
    if (!birth_data || typeof birth_data !== 'object') {
      return res.status(400).json({ error: 'birth_data is required' });
    }

    const shareId = crypto.randomBytes(5).toString('base64url'); // ~8 chars URL-safe
    const nowIso = new Date().toISOString();
    await saveShareData(shareId, { system, birth_data, views: 0, created_at: nowIso, last_viewed: null });

    const share_url = `${FRONTEND_ORIGIN}/share/${shareId}`;
    return res.json({ share_id: shareId, share_url });
  } catch (err) {
    console.error('Error generating share link:', err);
    return res.status(500).json({ error: 'Failed to generate share link' });
  }
});

app.get('/share/:id', async (req, res) => {
  try {
    const { id } = req.params;
    const data = await getShareData(id);
    if (!data) {
      return res.status(404).json({ error: 'Share link not found' });
    }
    // Update analytics: increment views and last_viewed timestamp
    const updated = {
      ...data,
      views: parseInt(data.views || 0, 10) + 1,
      last_viewed: new Date().toISOString(),
    };
    await saveShareData(id, updated);
    return res.json(updated);
  } catch (err) {
    console.error('Error retrieving share data:', err);
    return res.status(500).json({ error: 'Failed to retrieve share data' });
  }
});

// stats endpoint: returns only analytics metadata
app.get('/share/:id/stats', async (req, res) => {
  try {
    const { id } = req.params;
    const data = await getShareData(id);
    if (!data) {
      return res.status(404).json({ error: 'Share link not found' });
    }
    const stats = {
      views: parseInt(data.views || 0, 10),
      created_at: data.created_at || null,
      last_viewed: data.last_viewed || null,
      system: data.system || null,
    };
    return res.json(stats);
  } catch (err) {
    console.error('Error retrieving share stats:', err);
    return res.status(500).json({ error: 'Failed to retrieve share stats' });
  }
});

// Calculate Western Astrology
const calculateWesternAstrology = (birthDate) => {
  const date = new Date(birthDate);
  const month = date.getMonth() + 1; // 0-indexed
  const day = date.getDate();
  
  // Simple zodiac sign calculation (for demonstration)
  const zodiacSigns = [
    { name: 'Aries', start: { month: 3, day: 21 }, end: { month: 4, day: 19 } },
    { name: 'Taurus', start: { month: 4, day: 20 }, end: { month: 5, day: 20 } },
    { name: 'Gemini', start: { month: 5, day: 21 }, end: { month: 6, day: 20 } },
    { name: 'Cancer', start: { month: 6, day: 21 }, end: { month: 7, day: 22 } },
    { name: 'Leo', start: { month: 7, day: 23 }, end: { month: 8, day: 22 } },
    { name: 'Virgo', start: { month: 8, day: 23 }, end: { month: 9, day: 22 } },
    { name: 'Libra', start: { month: 9, day: 23 }, end: { month: 10, day: 22 } },
    { name: 'Scorpio', start: { month: 10, day: 23 }, end: { month: 11, day: 21 } },
    { name: 'Sagittarius', start: { month: 11, day: 22 }, end: { month: 12, day: 21 } },
    { name: 'Capricorn', start: { month: 12, day: 22 }, end: { month: 1, day: 19 } },
    { name: 'Aquarius', start: { month: 1, day: 20 }, end: { month: 2, day: 18 } },
    { name: 'Pisces', start: { month: 2, day: 19 }, end: { month: 3, day: 20 } }
  ];

  for (const sign of zodiacSigns) {
    if ((month === sign.start.month && day >= sign.start.day) || 
        (month === sign.end.month && day <= sign.end.day)) {
      return {
        system: 'Western Astrology',
        sign: sign.name,
        description: `As a ${sign.name}, you are known for your unique traits...`,
        elements: {
          sunSign: sign.name,
          moonSign: 'Calculated based on time and location',
          risingSign: 'Calculated based on exact time and location'
        }
      };
    }
  }
  
  return { error: 'Could not determine zodiac sign' };
};

// Calculate Saju (Korean Astrology)
const calculateSaju = (birthDate) => {
  // Simplified Saju calculation
  const year = birthDate.getFullYear();
  const month = birthDate.getMonth() + 1;
  const day = birthDate.getDate();
  const hour = birthDate.getHours();
  
  // Heavenly Stems and Earthly Branches (simplified)
  const heavenlyStems = ['Gap', 'Eul', 'Byeong', 'Jeong', 'Mu', 'Gi', 'Gyeong', 'Shin', 'Im', 'Gye'];
  const earthlyBranches = ['Ja', 'Chuk', 'In', 'Myo', 'Jin', 'Sa', 'Oh', 'Mi', 'Shin', 'Yu', 'Sul', 'Hae'];
  
  const stemIndex = (year - 4) % 10;
  const branchIndex = (year - 4) % 12;
  
  return {
    system: 'Saju (Korean Astrology)',
    pillars: {
      year: {
        heavenlyStem: heavenlyStems[stemIndex],
        earthlyBranch: earthlyBranches[branchIndex]
      },
      month: {
        heavenlyStem: 'Calculated',
        earthlyBranch: 'Calculated'
      },
      day: {
        heavenlyStem: 'Calculated',
        earthlyBranch: 'Calculated'
      },
      hour: {
        heavenlyStem: 'Calculated',
        earthlyBranch: 'Calculated'
      }
    },
    interpretation: 'Detailed Saju interpretation based on the four pillars...'
  };
};

// Calculate Zi Wei Dou Shu (Placeholder)
const calculateZiWeiDouShu = (birthDate) => {
  return {
    system: 'Zi Wei Dou Shu',
    palace: 'Life Palace',
    majorStars: ['Zi Wei', 'Tian Ji', 'Tai Yang', 'Wu Qu', 'Tian Tong', 'Lian Zhen', 'Tian Fu', 'Tai Yin', 'Tan Lang', 'Ju Men', 'Tian Xiang', 'Tian Liang', 'Po Jun'],
    interpretation: 'Detailed Zi Wei Dou Shu interpretation based on the birth chart...',
    note: 'This is a simplified representation. A full Zi Wei Dou Shu chart requires complex calculations.'
  };
};

// Main endpoint for astrological calculations
app.post('/api/calculate', (req, res) => {
  try {
    const { birthDate, birthTime, birthLocation } = req.body;
    
    if (!birthDate) {
      return res.status(400).json({ error: 'Birth date is required' });
    }
    
    const date = new Date(birthDate);
    if (isNaN(date.getTime())) {
      return res.status(400).json({ error: 'Invalid date format' });
    }
    
    // Set time if provided
    if (birthTime) {
      const [hours, minutes] = birthTime.split(':');
      date.setHours(parseInt(hours) || 0, parseInt(minutes) || 0);
    }
    
    // Set timezone if location is provided
    if (birthLocation) {
      // In a real app, you'd convert the location to a timezone
      // For now, we'll just use the local timezone
      console.log(`Location provided: ${birthLocation}`);
    }
    
    const western = calculateWesternAstrology(date);
    const saju = calculateSaju(date);
    const ziwei = calculateZiWeiDouShu(date);
    
    res.json({
      success: true,
      birthInfo: {
        date: date.toISOString(),
        location: birthLocation || 'Not specified'
      },
      readings: [western, saju, ziwei]
    });
    
  } catch (error) {
    console.error('Error calculating astrology:', error);
    res.status(500).json({ 
      success: false, 
      error: 'Failed to calculate astrology',
      details: error.message 
    });
  }
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
