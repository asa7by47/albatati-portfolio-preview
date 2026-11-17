const express = require('express');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');
const multer = require('multer');

const app = express();
const PORT = process.env.PORT || 3000;
// data/database.json is the content seed tracked in git (build_seo.py and the GitHub Pages preview read it).
// The running server works on data/live.json, copied from the seed on first start and git-ignored, so
// admin edits, contact messages and the password hash never reach the public repo and survive redeploys.
const SEED_FILE = path.join(__dirname, 'data', 'database.json');
const DB_FILE = path.join(__dirname, 'data', 'live.json');
const PUBLIC_DIR = path.join(__dirname, 'public');
const UPLOADS_DIR = path.join(PUBLIC_DIR, 'uploads');

if (!fs.existsSync(DB_FILE)) {
  fs.copyFileSync(SEED_FILE, DB_FILE);
}

// Ensure uploads directory exists
if (!fs.existsSync(UPLOADS_DIR)) {
  fs.mkdirSync(UPLOADS_DIR, { recursive: true });
}

// Middleware
app.disable('x-powered-by');
// Read the client IP from X-Forwarded-For only when a local reverse proxy (nginx etc.) sent the request.
app.set('trust proxy', 'loopback');
app.use((req, res, next) => {
  res.set({
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'SAMEORIGIN',
    'Referrer-Policy': 'strict-origin-when-cross-origin'
  });
  next();
});
app.use(express.json({ limit: '2mb' }));

// Database Helper Functions
function readDB() {
  try {
    const data = fs.readFileSync(DB_FILE, 'utf-8');
    return JSON.parse(data);
  } catch (err) {
    console.error('Error reading database:', err);
    return null;
  }
}

function writeDB(data) {
  try {
    const tmpFile = `${DB_FILE}.tmp`;
    fs.writeFileSync(tmpFile, JSON.stringify(data, null, 2), 'utf-8');
    fs.renameSync(tmpFile, DB_FILE);
    return true;
  } catch (err) {
    console.error('Error writing database:', err);
    return false;
  }
}

// Multer Storage Configuration
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, UPLOADS_DIR);
  },
  filename: (req, file, cb) => {
    const ext = path.extname(file.originalname);
    const cleanBase = path.basename(file.originalname, ext).replace(/[^\w-]/g, '_');
    const uniqueSuffix = `${Date.now()}_${Math.round(Math.random() * 1E6)}`;
    cb(null, `${cleanBase}_${uniqueSuffix}${ext}`);
  }
});
// Only images and PDFs: uploads are served from this same origin, so an uploaded .html/.svg could run script.
const ALLOWED_UPLOAD_EXTENSIONS = new Set(['.jpg', '.jpeg', '.png', '.webp', '.gif', '.pdf']);
const upload = multer({
  storage,
  limits: { fileSize: 50 * 1024 * 1024 },
  fileFilter: (req, file, cb) => {
    cb(null, ALLOWED_UPLOAD_EXTENSIONS.has(path.extname(file.originalname).toLowerCase()));
  }
});

// -----------------------------------------------------------
// ADMIN PASSWORD & SESSIONS
// -----------------------------------------------------------

const MIN_PASSWORD_LENGTH = 8;

// Stored as "salt:hash" (scrypt) in settings.admin_password_hash, never as plain text.
function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crypto.scryptSync(password, salt, 64).toString('hex');
  return `${salt}:${hash}`;
}

function verifyPassword(password, stored) {
  const [salt, hash] = String(stored || '').split(':');
  if (!salt || !hash) return false;
  const expected = Buffer.from(hash, 'hex');
  if (expected.length !== 64) return false;
  const actual = crypto.scryptSync(password, salt, expected.length);
  return crypto.timingSafeEqual(actual, expected);
}

// First start: the password comes from ADMIN_PASSWORD. Later the dashboard changes it.
// To reset a forgotten password, delete settings.admin_password_hash and restart with ADMIN_PASSWORD set.
function initAdminPassword() {
  const db = readDB();
  if (!db) process.exit(1);

  const hadPlainPassword = 'admin_password' in db.settings;
  delete db.settings.admin_password;

  if (!db.settings.admin_password_hash) {
    const initial = (process.env.ADMIN_PASSWORD || '').trim();
    if (initial.length < MIN_PASSWORD_LENGTH) {
      console.error(`No admin password set. Start once with ADMIN_PASSWORD (at least ${MIN_PASSWORD_LENGTH} characters), e.g.:`);
      console.error('  ADMIN_PASSWORD=\'your-password\' npm start');
      process.exit(1);
    }
    db.settings.admin_password_hash = hashPassword(initial);
  } else if (!hadPlainPassword) {
    return;
  }

  if (!writeDB(db)) process.exit(1);
}

// Random token per login, kept in memory: a server restart logs the admin out.
const SESSION_TTL_MS = 12 * 60 * 60 * 1000;
const sessions = new Map(); // token -> expiry timestamp

function bearerToken(req) {
  const header = req.headers.authorization || '';
  return header.startsWith('Bearer ') ? header.slice(7) : '';
}

function requireAdmin(req, res, next) {
  const token = bearerToken(req);
  const expires = sessions.get(token);
  if (expires && expires > Date.now()) {
    return next();
  }
  sessions.delete(token);
  return res.status(401).json({ success: false, error: 'غير مصرح لك بالدخول، يرجى تسجيل الدخول أولاً' });
}

// Fixed-window counter per client IP. In memory is enough for a single-server site.
function rateLimit({ windowMs, max, error }) {
  const hits = new Map(); // ip -> { count, resetAt }
  return (req, res, next) => {
    const now = Date.now();
    let entry = hits.get(req.ip);
    if (!entry || entry.resetAt <= now) {
      if (hits.size > 10000) {
        for (const [ip, e] of hits) if (e.resetAt <= now) hits.delete(ip);
      }
      entry = { count: 0, resetAt: now + windowMs };
      hits.set(req.ip, entry);
    }
    entry.count += 1;
    if (entry.count > max) {
      return res.status(429).json({ success: false, error });
    }
    next();
  };
}

const loginLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 10,
  error: 'محاولات دخول كثيرة، يرجى المحاولة بعد 15 دقيقة'
});
const contactLimiter = rateLimit({
  windowMs: 10 * 60 * 1000,
  max: 5,
  error: 'تم إرسال رسائل كثيرة، يرجى المحاولة لاحقاً'
});

// -----------------------------------------------------------
// PUBLIC API ENDPOINTS
// -----------------------------------------------------------

// 1. Get Public Website Data (Stripped of admin secrets)
app.get('/api/public/data', (req, res) => {
  const db = readDB();
  if (!db) {
    return res.status(500).json({ success: false, error: 'تعذر قراءة قاعدة البيانات' });
  }

  // Hide admin password from public
  const publicSettings = { ...db.settings };
  delete publicSettings.admin_password_hash;

  res.json({
    success: true,
    data: {
      settings: publicSettings,
      profile: db.profile,
      cv: db.cv,
      books: db.books,
      articles: db.articles,
      subjects: db.subjects,
      events: db.events,
    }
  });
});

// 2. Public Contact Form Submission
const CONTACT_FIELD_LIMITS = { name: 100, email: 200, phone: 30, subject: 200, message: 5000 };

app.post('/api/contact', contactLimiter, (req, res) => {
  const { name, email, phone, subject, message } = req.body || {};
  if (!name || !message) {
    return res.status(400).json({ success: false, error: 'يرجى كتابة الاسم والرسالة' });
  }
  const tooLong = Object.entries(CONTACT_FIELD_LIMITS)
    .some(([field, max]) => String(req.body[field] || '').length > max);
  if (tooLong) {
    return res.status(400).json({ success: false, error: 'النص المدخل أطول من المسموح' });
  }

  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const newMessage = {
    id: Date.now(),
    name: String(name).trim(),
    email: String(email || '').trim(),
    phone: String(phone || '').trim(),
    subject: String(subject || 'رسالة جديدة من الموقع').trim(),
    message: String(message).trim(),
    date: new Date().toLocaleString('ar-SA'),
    read: false
  };

  db.messages = db.messages || [];
  db.messages.unshift(newMessage);

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم إرسال رسالتك بنجاح، شكراً لتواصلك.' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر حفظ الرسالة، يرجى المحاولة لاحقاً' });
  }
});

// -----------------------------------------------------------
// ADMIN AUTHENTICATION
// -----------------------------------------------------------

// Login endpoint
app.post('/api/auth/login', loginLimiter, (req, res) => {
  const { password } = req.body || {};
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  if (typeof password !== 'string' || !verifyPassword(password.trim(), db.settings.admin_password_hash)) {
    return res.status(401).json({ success: false, error: 'كلمة المرور غير صحيحة' });
  }

  const now = Date.now();
  for (const [t, expires] of sessions) if (expires <= now) sessions.delete(t);
  const token = crypto.randomBytes(32).toString('hex');
  sessions.set(token, now + SESSION_TTL_MS);
  res.json({ success: true, token, message: 'تم تسجيل الدخول بنجاح' });
});

app.post('/api/auth/logout', (req, res) => {
  sessions.delete(bearerToken(req));
  res.json({ success: true });
});

// Verify token
app.get('/api/auth/verify', requireAdmin, (req, res) => {
  res.json({ success: true, valid: true });
});

// -----------------------------------------------------------
// ADMIN DASHBOARD CRUD ENDPOINTS
// -----------------------------------------------------------

// Get all admin data (including messages and raw settings)
app.get('/api/admin/data', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });
  delete db.settings.admin_password_hash;
  res.json({ success: true, data: db });
});

// File Upload endpoint (Images / PDFs)
app.post('/api/admin/upload', requireAdmin, upload.single('file'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ success: false, error: 'يرجى اختيار صورة (JPG, PNG, WEBP, GIF) أو ملف PDF' });
  }
  const fileUrl = `/uploads/${req.file.filename}`;
  res.json({
    success: true,
    fileUrl,
    filename: req.file.filename,
    originalName: req.file.originalname,
    size: req.file.size
  });
});

// Update Settings
app.put('/api/admin/settings', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { site_title, contact_email, phone, address, hero_tagline, hero_bio, new_password, admin_password } = req.body;

  const pass = String(new_password || admin_password || '').trim();
  if (pass && pass.length < MIN_PASSWORD_LENGTH) {
    return res.status(400).json({ success: false, error: `كلمة المرور يجب أن لا تقل عن ${MIN_PASSWORD_LENGTH} خانات` });
  }

  if (site_title) db.settings.site_title = site_title;
  if (contact_email) db.settings.contact_email = contact_email;
  if (phone) db.settings.phone = phone;
  if (address) db.settings.address = address;
  if (hero_tagline) db.settings.hero_tagline = hero_tagline;
  if (hero_bio) db.settings.hero_bio = hero_bio;
  if (pass) db.settings.admin_password_hash = hashPassword(pass);

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث الإعدادات بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// Dedicated Change Password Endpoint
app.put('/api/admin/change-password', requireAdmin, (req, res) => {
  const { new_password, confirm_password } = req.body;
  if (typeof new_password !== 'string' || new_password.trim().length < MIN_PASSWORD_LENGTH) {
    return res.status(400).json({ success: false, error: `كلمة المرور يجب أن لا تقل عن ${MIN_PASSWORD_LENGTH} خانات` });
  }
  if (confirm_password && new_password.trim() !== confirm_password.trim()) {
    return res.status(400).json({ success: false, error: 'كلمة المرور وتأكيدها غير متطابقين' });
  }

  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في قراءة الخادم' });

  db.settings.admin_password_hash = hashPassword(new_password.trim());
  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تغيير كلمة مرور المدير بنجاح!' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر حفظ كلمة المرور' });
  }
});

// Update Profile & Qualifications
app.put('/api/admin/profile', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { arabic_name, english_name, honorific_ar, titles, photo, qualifications, cv_summary } = req.body;

  // The dashboard sends the name as three separate fields.
  if (arabic_name) {
    db.profile.name = { ...db.profile.name, arabic: arabic_name, english: english_name || '', honorific_ar: honorific_ar || '' };
  }
  if (titles) db.profile.titles = titles;
  if (photo) db.profile.photo = photo;
  if (qualifications) db.profile.academic_qualifications = qualifications;
  if (cv_summary) db.cv.summary = cv_summary;

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث البيانات الشخصية والمؤهلات بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// BOOKS CRUD
app.post('/api/admin/books', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { title, date, description, cover_image, pdf_file } = req.body;
  if (!title) return res.status(400).json({ success: false, error: 'عنوان الكتاب مطلوب' });

  const nextId = db.books.length > 0 ? Math.max(...db.books.map(b => b.id || 0)) + 1 : 1;
  const newBook = {
    id: nextId,
    key: `book_${nextId}`,
    title: title.trim(),
    date: date ? date.trim() : new Date().getFullYear().toString(),
    description: (description || '').trim(),
    cover_image: cover_image || '',
    pdf_file: pdf_file || ''
  };

  db.books.push(newBook);
  if (writeDB(db)) {
    res.json({ success: true, message: 'تمت إضافة الكتاب بنجاح', book: newBook });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.put('/api/admin/books/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const bookId = parseInt(req.params.id, 10);
  const bookIndex = db.books.findIndex(b => b.id === bookId);
  if (bookIndex === -1) return res.status(404).json({ success: false, error: 'الكتاب غير موجود' });

  const { title, date, description, cover_image, pdf_file } = req.body;
  if (title) db.books[bookIndex].title = title.trim();
  if (date !== undefined) db.books[bookIndex].date = date.trim();
  if (description !== undefined) db.books[bookIndex].description = description.trim();
  if (cover_image !== undefined) db.books[bookIndex].cover_image = cover_image;
  if (pdf_file !== undefined) db.books[bookIndex].pdf_file = pdf_file;

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث الكتاب بنجاح', book: db.books[bookIndex] });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.delete('/api/admin/books/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const bookId = parseInt(req.params.id, 10);
  const initialLen = db.books.length;
  db.books = db.books.filter(b => b.id !== bookId);

  if (db.books.length === initialLen) {
    return res.status(404).json({ success: false, error: 'الكتاب غير موجود' });
  }

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم حذف الكتاب بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// ARTICLES CRUD
app.post('/api/admin/articles', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { title, date, content, image } = req.body;
  if (!title || !content) return res.status(400).json({ success: false, error: 'عنوان المقال والمحتوى مطلوبان' });

  const nextId = db.articles.length > 0 ? Math.max(...db.articles.map(a => a.id || 0)) + 1 : 1;
  const newArticle = {
    id: nextId,
    key: `article_${nextId}`,
    title: title.trim(),
    date: date ? date.trim() : new Date().toLocaleDateString('ar-SA'),
    content: content.trim(),
    image: image || ''
  };

  db.articles.unshift(newArticle);
  if (writeDB(db)) {
    res.json({ success: true, message: 'تمت إضافة المقال بنجاح', article: newArticle });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.put('/api/admin/articles/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const artId = parseInt(req.params.id, 10);
  const artIndex = db.articles.findIndex(a => a.id === artId);
  if (artIndex === -1) return res.status(404).json({ success: false, error: 'المقال غير موجود' });

  const { title, date, content, image } = req.body;
  if (title) db.articles[artIndex].title = title.trim();
  if (date !== undefined) db.articles[artIndex].date = date.trim();
  if (content !== undefined) db.articles[artIndex].content = content.trim();
  if (image !== undefined) db.articles[artIndex].image = image;

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث المقال بنجاح', article: db.articles[artIndex] });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.delete('/api/admin/articles/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const artId = parseInt(req.params.id, 10);
  const initialLen = db.articles.length;
  db.articles = db.articles.filter(a => a.id !== artId);

  if (db.articles.length === initialLen) {
    return res.status(404).json({ success: false, error: 'المقال غير موجود' });
  }

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم حذف المقال بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// SUBJECTS CRUD
app.post('/api/admin/subjects', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { title, subtitle, date, content, image } = req.body;
  if (!title) return res.status(400).json({ success: false, error: 'عنوان الموضوع مطلوب' });

  const nextId = db.subjects.length > 0 ? Math.max(...db.subjects.map(s => s.id || 0)) + 1 : 1;
  const newSubject = {
    id: nextId,
    key: `subject_${nextId}`,
    title: title.trim(),
    subtitle: (subtitle || '').trim(),
    date: date ? date.trim() : new Date().toLocaleDateString('ar-SA'),
    content: (content || '').trim(),
    image: image || ''
  };

  db.subjects.unshift(newSubject);
  if (writeDB(db)) {
    res.json({ success: true, message: 'تمت إضافة الموضوع بنجاح', subject: newSubject });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.put('/api/admin/subjects/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const subId = parseInt(req.params.id, 10);
  const subIndex = db.subjects.findIndex(s => s.id === subId);
  if (subIndex === -1) return res.status(404).json({ success: false, error: 'الموضوع غير موجود' });

  const { title, subtitle, date, content, image } = req.body;
  if (title) db.subjects[subIndex].title = title.trim();
  if (subtitle !== undefined) db.subjects[subIndex].subtitle = subtitle.trim();
  if (date !== undefined) db.subjects[subIndex].date = date.trim();
  if (content !== undefined) db.subjects[subIndex].content = content.trim();
  if (image !== undefined) db.subjects[subIndex].image = image;

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث الموضوع بنجاح', subject: db.subjects[subIndex] });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.delete('/api/admin/subjects/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const subId = parseInt(req.params.id, 10);
  const initialLen = db.subjects.length;
  db.subjects = db.subjects.filter(s => s.id !== subId);

  if (db.subjects.length === initialLen) {
    return res.status(404).json({ success: false, error: 'الموضوع غير موجود' });
  }

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم حذف الموضوع بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// EVENTS & GALLERIES CRUD
app.post('/api/admin/events', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const { title, date, content, images } = req.body;
  if (!title) return res.status(400).json({ success: false, error: 'عنوان المشروع/الفعالية مطلوب' });

  const nextId = db.events.length > 0 ? Math.max(...db.events.map(e => e.id || 0)) + 1 : 1;
  const imgList = Array.isArray(images) ? images : (images ? [images] : []);

  const newEvent = {
    id: nextId,
    title: title.trim(),
    date: date ? date.trim() : new Date().toLocaleDateString('ar-SA'),
    content: (content || '').trim(),
    is_gallery: imgList.length > 1,
    image_count: imgList.length,
    images: imgList
  };

  db.events.unshift(newEvent);
  if (writeDB(db)) {
    res.json({ success: true, message: 'تمت إضافة الفعالية/المشروع بنجاح', event: newEvent });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.put('/api/admin/events/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const evId = parseInt(req.params.id, 10);
  const evIndex = db.events.findIndex(e => e.id === evId);
  if (evIndex === -1) return res.status(404).json({ success: false, error: 'المشروع غير موجود' });

  const { title, date, content, images } = req.body;
  if (title) db.events[evIndex].title = title.trim();
  if (date !== undefined) db.events[evIndex].date = date.trim();
  if (content !== undefined) db.events[evIndex].content = content.trim();
  if (images !== undefined && Array.isArray(images)) {
    db.events[evIndex].images = images;
    db.events[evIndex].image_count = images.length;
    db.events[evIndex].is_gallery = images.length > 1;
  }

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم تحديث المشروع بنجاح', event: db.events[evIndex] });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

app.delete('/api/admin/events/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const evId = parseInt(req.params.id, 10);
  const initialLen = db.events.length;
  db.events = db.events.filter(e => e.id !== evId);

  if (db.events.length === initialLen) {
    return res.status(404).json({ success: false, error: 'المشروع غير موجود' });
  }

  if (writeDB(db)) {
    res.json({ success: true, message: 'تم حذف المشروع بنجاح' });
  } else {
    res.status(500).json({ success: false, error: 'تعذر الحفظ' });
  }
});

// MESSAGES MANAGEMENT
app.put('/api/admin/messages/:id/read', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const msgId = parseInt(req.params.id, 10);
  const msg = db.messages.find(m => m.id === msgId);
  if (msg) {
    msg.read = true;
    writeDB(db);
  }
  res.json({ success: true });
});

app.delete('/api/admin/messages/:id', requireAdmin, (req, res) => {
  const db = readDB();
  if (!db) return res.status(500).json({ success: false, error: 'خطأ في الخادم' });

  const msgId = parseInt(req.params.id, 10);
  db.messages = (db.messages || []).filter(m => m.id !== msgId);
  writeDB(db);
  res.json({ success: true, message: 'تم حذف الرسالة' });
});

// -----------------------------------------------------------
// STATIC ASSETS & SPA ROUTING
// -----------------------------------------------------------

const registerSeoPages = require('./seo-pages');
registerSeoPages(app, { readDB });

// Only these two folders are web-visible. The project root (server.js, data/database.json
// with the password hash and contact messages) must never be served.
app.use('/extracted_data', express.static(path.join(__dirname, 'extracted_data')));
app.use(express.static(PUBLIC_DIR));

// Fallback route for SPA & 404 handler
app.use((req, res) => {
  if (req.path.startsWith('/api')) {
    return res.status(404).json({ success: false, error: 'المسار المطلوب غير موجود (404)' });
  }
  if (req.method === 'GET') {
    return res.status(404).send(registerSeoPages.renderNotFoundHtml());
  }
  res.status(404).json({ success: false, error: 'المسار المطلوب غير موجود (404)' });
});

// Global Error Handler
app.use((err, req, res, next) => {
  console.error('Unhandled Error:', err);
  res.status(500).json({ success: false, error: 'حدث خطأ غير متوقع في الخادم' });
});

// Start Server
initAdminPassword();
app.listen(PORT, () => {
  console.log(`====================================================`);
  console.log(`🚀 منصة د. م. عبدالمجيد البطاطي تعمل الآن بنجاح!`);
  console.log(`🌐 الموقع العام:       http://localhost:${PORT}`);
  console.log(`🔐 لوحة التحكم الإدارية: http://localhost:${PORT}/admin`);
  console.log(`====================================================`);
});
