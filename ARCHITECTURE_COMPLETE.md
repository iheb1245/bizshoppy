# 🏗️ Architecture Complète du Projet BizShoppy

## 📊 Vue d'ensemble

Le projet **BizShoppy** est une **plateforme multi-acteurs** (Acheteurs, Vendeurs, Administrateurs) avec une architecture **3-tier** (Frontend, Backend, Database) + services externes.

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENTS                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  Navigateurs Web (Desktop, Mobile, Tablet)               │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            ↓ HTTP/HTTPS
┌─────────────────────────────────────────────────────────────────┐
│                  FRONTEND (Next.js 16.2.6)                      │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  • Server-Side Rendering (SSR)                           │  │
│  │  • Client-Side Rendering (CSR)                           │  │
│  │  • Static Generation (SSG)                               │  │
│  │  • Real-time Updates via WebSocket                       │  │
│  │  • State Management (Zustand, Context API)               │  │
│  │  • TypeScript + React 18                                 │  │
│  └───────────────────────────────────────────────────────────┘  │
                            ↓ REST API / WebSocket
┌─────────────────────────────────────────────────────────────────┐
│                  BACKEND (Express.js / Node.js)                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  • MVC Architecture                                       │  │
│  │  • REST API Endpoints                                    │  │
│  │  • Real-time Events (Socket.io)                          │  │
│  │  • JWT Authentication + 2FA                              │  │
│  │  • Email & Notification Services                         │  │
│  │  • File Upload Management                                │  │
│  │  • Role-based Access Control (RBAC)                      │  │
│  └───────────────────────────────────────────────────────────┘  │
                            ↓ SQL Queries
┌─────────────────────────────────────────────────────────────────┐
│                    DATABASE (MySQL)                             │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  • 30+ Tables                                             │  │
│  │  • Connection Pooling                                    │  │
│  │  • Transactions & ACID Compliance                        │  │
│  │  • Indexed Queries for Performance                       │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         ↓ API Calls          ↓ Webhooks         ↓ Email
┌──────────────────────────────────────────────────────────────────┐
│              SERVICES EXTERNES & INTÉGRATIONS                    │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  • SendGrid / SMTP → Email Service                        │  │
│  │  • Groq (LLM) → Chatbot AI (Llama-3.3-70b)              │  │
│  │  • Redis → Response Caching                              │  │
│  │  • WebSocket → Real-time Notifications                   │  │
│  │  • File Storage → Product Images, Logos, Uploads         │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Caractéristiques Architecturales

### 1. **Pattern MVC (Model-View-Controller)**

```
Controllers/
├── Auth.js          → Authentification & Gestion utilisateurs
├── Shop.js          → Gestion des boutiques
├── Product.js       → Gestion des produits
├── Order.js         → Gestion des commandes
├── Cart.js          → Gestion du panier
├── Dashboard.js     → Tableaux de bord & Statistiques
└── SellerWebsite.js → Builder de sites vendeurs

         ↓ Utilise les

Services/
├── auth.js              → Logique authentification
├── authService.js       → Service acheteur
├── sellerAuth.js        → Service vendeur
├── shop.js              → Logique boutiques
├── product.js           → Logique produits
├── order.js             → Logique commandes
├── notifications.js     → Service email/SMS
├── sellerPageService.js → Service pages vendeur
└── sellerThemeService.js→ Service thème vendeur

         ↓ Accèdent aux

Models/
├── UserModel.js
├── ShopModel.js
├── ProductModel.js
├── OrderModel.js
└── [20+ autres modèles]
```

### 2. **Authentication & Security**

```
Login Flow:
User Input
    ↓
POST /api/auth/login
    ↓
Verify Email & Password (bcrypt)
    ↓
Check 2FA Status:
  ├─ 2FA Disabled → Generate JWT Token → Return to Dashboard
  ├─ 2FA Enabled → Send OTP via Email → Return tempToken
  └─ Wait for Verification
    ↓
POST /api/auth/verify-2fa
    ↓
Verify OTP Code
    ↓
Generate Final JWT Token → Access Dashboard

Token Structure (JWT):
{
  "sub": userId,
  "email": "user@email.com",
  "role": "buyer|seller|admin",
  "twofaPending": true|false,
  "iat": 1717858400,
  "exp": 1717944800
}
```

**Sécurité Appliquée:**
- ✅ JWT Authentication avec expiration
- ✅ 2FA (Two-Factor Authentication) par email
- ✅ Password hashing (bcrypt, 10 rounds)
- ✅ HMAC-SHA256 pour APIs externes
- ✅ CORS Protection
- ✅ Rate Limiting
- ✅ Input Validation
- ✅ Security Headers (HSTS, X-Frame-Options, etc.)

### 3. **Rôles & Permissions (RBAC)**

```
┌─────────────────────────────────────────────┐
│           RÔLES UTILISATEUR                 │
├─────────────────────────────────────────────┤
│                                             │
│  👤 BUYER (Acheteur)                       │
│  ├─ Voir produits & boutiques              │
│  ├─ Ajouter au panier                      │
│  ├─ Créer commandes                        │
│  ├─ Accès dashboard acheteur               │
│  ├─ Gestion compte                         │
│  └─ Support client                         │
│                                             │
│  🏪 SELLER (Vendeur)                       │
│  ├─ Créer/Gérer boutique                   │
│  ├─ Ajouter produits                       │
│  ├─ Voir commandes                         │
│  ├─ Accès dashboard vendeur                │
│  ├─ Gérer inventaire                       │
│  ├─ Builder de site                        │
│  ├─ Recevoir paiements                     │
│  └─ Analytics & Rapports                   │
│                                             │
│  👨‍💼 ADMIN (Administrateur)                │
│  ├─ Gestion complète utilisateurs          │
│  ├─ Vérification boutiques                 │
│  ├─ Suspension/Désactivation               │
│  ├─ Gestion disputes                       │
│  ├─ Voir toutes les commandes              │
│  ├─ Analytics globales                     │
│  └─ Configuration système                  │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🎨 FRONTEND Architecture (Next.js)

### Structure des Dossiers

```
Frontend-BizShoppy/
│
├── app/                    # App Router (Next.js 13+)
│   ├── page.tsx           # Homepage
│   ├── login/page.tsx     # Login page (unified)
│   ├── signup/page.tsx    # Signup page
│   │
│   ├── buyer/
│   │   ├── dashboard/page.tsx          # Buyer dashboard
│   │   ├── products/page.tsx           # Product listing
│   │   ├── cart/page.tsx               # Shopping cart
│   │   ├── checkout/page.tsx           # Checkout
│   │   ├── orders/page.tsx             # Order history
│   │   └── profile/page.tsx            # Profile management
│   │
│   ├── seller/
│   │   ├── dashboard/page.tsx          # Seller dashboard
│   │   ├── products/page.tsx           # Product management
│   │   ├── shops/page.tsx              # Shop management
│   │   ├── orders/page.tsx             # Order management
│   │   ├── analytics/page.tsx          # Analytics
│   │   └── website/                    # Website builder
│   │       ├── gestion-des-pages/
│   │       ├── theme/
│   │       ├── seo-social/
│   │       └── header-footer/
│   │
│   ├── admin/
│   │   ├── dashboard/page.tsx
│   │   ├── users/page.tsx
│   │   ├── shops/page.tsx
│   │   ├── disputes/page.tsx
│   │   └── analytics/page.tsx
│   │
│   └── verify-2fa/page.tsx  # 2FA verification
│
├── components/             # Réutilisable UI Components
│   ├── navbar/
│   ├── sidebar/
│   ├── forms/
│   ├── tables/
│   ├── modals/
│   └── cards/
│
├── hooks/                  # Custom React Hooks
│   ├── useAuth.ts         # Authentication hook
│   ├── useSellerWebsite.ts # Website builder hook
│   ├── useCart.ts         # Shopping cart hook
│   └── useNotifications.ts # Notifications hook
│
├── lib/                    # Utilities & Helpers
│   ├── api/
│   │   ├── auth.ts        # Auth API client
│   │   ├── products.ts    # Products API client
│   │   ├── orders.ts      # Orders API client
│   │   └── sellerApi.ts   # Seller API client
│   ├── utils/
│   │   ├── validation.ts
│   │   ├── formatting.ts
│   │   └── constants.ts
│   └── middleware/
│       └── auth.ts        # Authentication middleware
│
├── context/               # React Context
│   └── AuthContext.tsx    # Global auth state
│
├── store/                 # Zustand Store
│   ├── authStore.ts      # Auth store
│   ├── cartStore.ts      # Cart store
│   └── compareStore.ts   # Product comparison store
│
├── types/                 # TypeScript Types
│   ├── user.ts
│   ├── product.ts
│   ├── order.ts
│   └── shop.ts
│
├── styles/               # Global & Component Styles
│   ├── globals.css
│   └── tailwind.css
│
├── public/               # Static Assets
│   ├── images/
│   ├── icons/
│   └── fonts/
│
└── next.config.ts        # Next.js Configuration
```

### State Management Pattern

```
┌──────────────────────────────────────────────┐
│         STATE MANAGEMENT LAYERS              │
├──────────────────────────────────────────────┤
│                                              │
│  1️⃣ GLOBAL STATE (Zustand + Context)       │
│  ├─ authStore        → User auth state      │
│  ├─ cartStore        → Shopping cart        │
│  └─ compareStore     → Product comparison   │
│                                              │
│  2️⃣ LOCAL STATE (React useState)            │
│  ├─ Form inputs                             │
│  ├─ Modal visibility                        │
│  └─ Loading states                          │
│                                              │
│  3️⃣ SERVER STATE (React Query/SWR)         │
│  ├─ API responses                           │
│  ├─ Cache management                        │
│  └─ Revalidation                            │
│                                              │
└──────────────────────────────────────────────┘
```

### Data Flow Example (Product Purchase)

```
User Browse Products
         ↓
GET /api/products (fetched via SWR)
         ↓
Display in UI (with cache)
         ↓
User Clicks "Add to Cart"
         ↓
cartStore.addItem(productId)
         ↓
localStorage persisted
         ↓
Cart Counter Updated
         ↓
User Clicks "Checkout"
         ↓
POST /api/orders (with JWT)
         ↓
Backend Validates & Creates Order
         ↓
Response with Order Confirmation
         ↓
Frontend Updates UI
         ↓
Redirect to /buyer/orders/:orderId
```

---

## ⚙️ BACKEND Architecture (Express.js)

### Structure des Dossiers

```
Backend-BizShoppy/
│
├── server.js             # Entry point - Initialize Express
├── db.js                 # MySQL Connection Pool
├── socket.js             # Socket.io Configuration
│
├── config/
│   └── constants.js      # App constants (JWT_SECRET, PORT, etc.)
│
├── constants/
│   ├── messages.js       # Error/Success messages (i18n keys)
│   ├── reasons.js        # Suspension reasons
│   ├── roles.js          # User roles
│   └── statuses.js       # Entity statuses
│
├── controllers/          # Request handlers (MVC pattern)
│   ├── Auth.js          # Authentication endpoints
│   ├── Shop.js          # Shop CRUD
│   ├── Product.js       # Product CRUD
│   ├── Order.js         # Order management
│   ├── Cart.js          # Cart operations
│   ├── Dashboard.js     # Dashboard data
│   ├── Dispute.js       # Dispute resolution
│   ├── SellerWebsite.js # Website builder
│   └── index.js         # Export all controllers
│
├── services/            # Business Logic
│   ├── auth.js          # Auth service (buyer)
│   ├── sellerAuth.js    # Auth service (seller)
│   ├── shop.js          # Shop service
│   ├── product.js       # Product service
│   ├── order.js         # Order service
│   ├── cart.js          # Cart service
│   ├── notifications.js # Email/SMS service
│   ├── sellerPageService.js      # Website pages
│   ├── sellerThemeService.js     # Website theme
│   ├── fraudCheck.js    # Fraud detection
│   └── templateManager.js # Email templates
│
├── models/              # Database Models
│   ├── UserModel.js
│   ├── ShopModel.js
│   ├── ProductModel.js
│   ├── OrderModel.js
│   ├── CartModel.js
│   └── [20+ other models]
│
├── routes/              # API Routes
│   ├── index.js         # Main router
│   ├── auth.js          # /api/auth/* routes
│   ├── shops.js         # /api/shops/* routes
│   ├── products.js      # /api/products/* routes
│   ├── orders.js        # /api/orders/* routes
│   ├── cart.js          # /api/cart/* routes
│   └── seller/
│       ├── index.js
│       ├── website.js   # Seller website routes
│       └── dashboard.js # Seller dashboard routes
│
├── middleware/          # Express Middleware
│   ├── auth.js          # JWT verification
│   ├── validation.js    # Input validation
│   ├── errorHandler.js  # Global error handling
│   ├── logging.js       # Request logging
│   └── cors.js          # CORS configuration
│
├── utils/               # Helper Functions
│   ├── validators.js    # Validation schemas
│   ├── formatters.js    # Response formatting
│   ├── helpers.js       # Utility functions
│   └── crypto.js        # Encryption/Hashing
│
├── migrations/          # Database Migrations
│   ├── 001-create-tables.sql
│   ├── 002-add-2fa.sql
│   ├── 003-seller-website.sql
│   └── [...]
│
├── templates/           # Email Templates
│   ├── welcome.hbs
│   ├── otp.hbs
│   ├── order-confirmation.hbs
│   └── [...]
│
├── public/              # Static Files
│   ├── uploads/         # User uploads
│   └── images/          # Static images
│
└── package.json         # Dependencies
```

### REST API Endpoints Structure

```
Authentication:
  POST   /api/auth/signup           → Register user
  POST   /api/auth/login            → Login (with 2FA)
  POST   /api/auth/verify-2fa       → Verify OTP code
  POST   /api/auth/refresh-token    → Refresh JWT
  POST   /api/auth/logout           → Logout
  GET    /api/auth/me               → Get current user
  POST   /api/auth/change-password  → Change password
  POST   /api/auth/forgot-password  → Reset password

Shop Management:
  GET    /api/shops                 → List all shops
  GET    /api/shops/:id             → Get shop details
  POST   /api/shops                 → Create shop (seller)
  PATCH  /api/shops/:id             → Update shop (seller)
  DELETE /api/shops/:id             → Delete shop (seller)
  GET    /api/shops/:id/stats       → Shop statistics

Product Management:
  GET    /api/products              → List products
  GET    /api/products/:id          → Get product
  POST   /api/products              → Create product (seller)
  PATCH  /api/products/:id          → Update product (seller)
  DELETE /api/products/:id          → Delete product (seller)
  POST   /api/products/:id/images   → Upload images

Order Management:
  GET    /api/orders                → List orders
  GET    /api/orders/:id            → Get order
  POST   /api/orders                → Create order (buyer)
  PATCH  /api/orders/:id/status     → Update status (seller)
  POST   /api/orders/:id/cancel     → Cancel order

Cart:
  GET    /api/cart                  → Get cart
  POST   /api/cart/items            → Add item
  DELETE /api/cart/items/:id        → Remove item
  PATCH  /api/cart/items/:id        → Update quantity

Dashboard:
  GET    /api/seller/dashboard      → Seller dashboard data
  GET    /api/buyer/dashboard       → Buyer dashboard data
  GET    /api/admin/dashboard       → Admin dashboard data

Seller Website:
  GET    /api/seller/website/pages  → List pages
  POST   /api/seller/website/pages  → Create page
  PATCH  /api/seller/website/pages/:id → Update page
  DELETE /api/seller/website/pages/:id → Delete page
  GET|PATCH /api/seller/website/theme   → Theme management
  GET|PATCH /api/seller/website/seo     → SEO config
```

### Request/Response Pattern

```
Request:
POST /api/auth/login
{
  "email": "user@email.com",
  "password": "securePassword123"
}

Response (Success - 200):
{
  "success": true,
  "data": {
    "user": { ... },
    "token": "eyJhbGc...",
    "twoFaEmailSent": true,
    "requiresTwoFactor": true
  },
  "message": "Please verify with your 2FA code"
}

Response (Error - 400):
{
  "success": false,
  "error": "Invalid email or password",
  "statusCode": 400
}
```

---

## 🗄️ DATABASE Architecture (MySQL)

### Main Tables

```
┌─────────────────────────────────────────────────────────────────┐
│                     CORE TABLES                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  users                      → User accounts                     │
│  ├─ id (PK)                                                    │
│  ├─ email, password, name                                      │
│  ├─ role (buyer|seller|admin)                                  │
│  ├─ two_fa_enabled, two_fa_verified                            │
│  └─ created_at, updated_at                                     │
│                                                                 │
│  shops                      → Seller shops                      │
│  ├─ id (PK)                                                    │
│  ├─ seller_id (FK → users)                                     │
│  ├─ name, description, logo_url, status                        │
│  ├─ verified (admin verification)                              │
│  └─ created_at, updated_at                                     │
│                                                                 │
│  products                   → Product catalog                   │
│  ├─ id (PK)                                                    │
│  ├─ shop_id (FK → shops)                                       │
│  ├─ name, description, price, stock                            │
│  ├─ category, status (ACTIVE|INACTIVE|DELETED)                │
│  └─ created_at, updated_at                                     │
│                                                                 │
│  product_images             → Product images                    │
│  ├─ id (PK)                                                    │
│  ├─ product_id (FK → products)                                 │
│  ├─ image_url, alt_text, is_primary                            │
│  └─ created_at                                                 │
│                                                                 │
│  orders                     → Customer orders                   │
│  ├─ id (PK)                                                    │
│  ├─ buyer_id (FK → users)                                      │
│  ├─ shop_id (FK → shops)                                       │
│  ├─ total_amount, status (PENDING|CONFIRMED|SHIPPED)           │
│  ├─ shipping_address, payment_method                           │
│  └─ created_at, updated_at                                     │
│                                                                 │
│  order_items                → Items in orders                   │
│  ├─ id (PK)                                                    │
│  ├─ order_id (FK → orders)                                     │
│  ├─ product_id (FK → products)                                 │
│  ├─ quantity, unit_price, subtotal                             │
│  └─ created_at                                                 │
│                                                                 │
│  cart_items                 → Shopping cart                     │
│  ├─ id (PK)                                                    │
│  ├─ buyer_id (FK → users)                                      │
│  ├─ product_id (FK → products)                                 │
│  ├─ quantity, added_at                                         │
│  └─ updated_at                                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                  WEBSITE BUILDER TABLES                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  seller_pages               → Website pages                    │
│  ├─ id (PK)                                                    │
│  ├─ seller_id, shop_id (FK)                                    │
│  ├─ title, slug, content, layout                               │
│  └─ published, deleted_at                                      │
│                                                                 │
│  seller_themes             → Website themes                    │
│  ├─ id (PK)                                                    │
│  ├─ seller_id, shop_id (FK)                                    │
│  ├─ primary_color, secondary_color, font_family               │
│  ├─ logo_path, banner_path                                     │
│  └─ updated_at                                                 │
│                                                                 │
│  seller_navigation         → Navigation menu                   │
│  ├─ id (PK)                                                    │
│  ├─ seller_id, shop_id (FK)                                    │
│  ├─ menu_items (JSON)                                          │
│  └─ updated_at                                                 │
│                                                                 │
│  seller_seo_config        → SEO settings                       │
│  ├─ id (PK)                                                    │
│  ├─ seller_id, shop_id (FK)                                    │
│  ├─ meta_title, meta_description, keywords                     │
│  └─ updated_at                                                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              SYSTEM & SECURITY TABLES                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  email_verifications       → Email verification tokens          │
│  ├─ id (PK)                                                    │
│  ├─ user_id (FK → users)                                       │
│  ├─ token, expires_at                                          │
│  └─ verified_at                                                │
│                                                                 │
│  audit_logs                → System audit trail                │
│  ├─ id (PK)                                                    │
│  ├─ user_id, action, entity_type                               │
│  ├─ changes (JSON)                                             │
│  └─ created_at                                                 │
│                                                                 │
│  disputes                  → Order disputes                     │
│  ├─ id (PK)                                                    │
│  ├─ order_id, buyer_id, seller_id (FK)                        │
│  ├─ reason, status (OPEN|RESOLVED|REJECTED)                   │
│  └─ resolution, resolved_at                                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Database Relationships

```
users (1) ─────── (many) shops
  ↓                        ↓
  ├─ Seller Info     (1) ─── (many) products
  ├─ Buyer Info             ↓
  └─ Admin Info      (1) ─── (many) product_images
         ↑
         │
    (many) orders ─── (many) order_items ─── (many) products
         ↑
         │
    (many) cart_items ─── (many) products
         ↑
         │
    (many) disputes

Website Builder Relations:
shops ────── seller_pages
  ├──── seller_themes
  ├──── seller_navigation
  ├──── seller_seo_config
  ├──── seller_footer_config
  └──── seller_social_links
```

---

## 🤖 AI & Services Architecture

### 1. **Chatbot AI (Groq + Llama)**

```
┌─────────────────────────────────────────────────────────────┐
│             CHATBOT AI PIPELINE                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  User Input: "I want iPhone 15 under $1000"               │
│         ↓                                                  │
│  Intent Detection:                                        │
│    - Product Search? ✓                                    │
│    - Price Filter? ✓                                      │
│    - Category? Electronics ✓                              │
│         ↓                                                  │
│  Query Optimization:                                      │
│    - Extract Keywords: ["iPhone 15", "under $1000"]       │
│    - Build DB Query: WHERE name LIKE '%iPhone%'           │
│      AND price <= 1000                                    │
│         ↓                                                  │
│  Cache Check (Redis):                                     │
│    - Key: md5("product_search_iphone_15_1000")           │
│    - Hit? Return cached response (35ms)                   │
│    - Miss? Continue...                                    │
│         ↓                                                  │
│  Database Query (MySQL):                                  │
│    - Fetch matching products                              │
│    - Return 5-10 results with rating                      │
│    - Time: ~180ms                                         │
│         ↓                                                  │
│  LLM Processing (Groq):                                   │
│    - Model: Llama-3.3-70b-versatile                        │
│    - System Prompt: 500+ lines instructions               │
│    - User Query + Context                                 │
│    - Generate natural response (< 100ms)                  │
│         ↓                                                  │
│  Response:                                                │
│    "I found 3 iPhone 15 models under $1000:               │
│     - iPhone 15 (128GB): $899                             │
│     - iPhone 15 Plus: $949                                │
│     - Rating: 4.5/5 ⭐"                                   │
│         ↓                                                  │
│  Cache Response (1 hour TTL):                             │
│    - Store in Redis                                       │
│    - Reuse for similar queries                            │
│         ↓                                                  │
│  Analytics:                                               │
│    - Log user intent                                      │
│    - Log response quality (👍/👎)                          │
│    - Update knowledge base                                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Knowledge Base Structure (14 Sections):**
- FAQ Common Questions (100+ keywords)
- Product Search & Filters
- Order Tracking
- Complaint Handling
- Product Recommendations
- Price Comparisons
- Escalation Procedures
- Payment & Billing
- Shipping & Delivery
- Returns & Refunds
- Account Management
- Technical Support
- Seller Information
- General Information

### 2. **Email Service**

```
Trigger Events:
  └─ User Registration
  └─ Email Verification
  └─ 2FA Code
  └─ Order Confirmation
  └─ Order Status Update
  └─ Password Reset
  └─ Dispute Notification
         ↓
Service Selection:
  ├─ SendGrid (Production)
  ├─ SMTP (Development/Fallback)
  └─ Email Templates (Handlebars)
         ↓
Email Rendering:
  - Template loading
  - Variable substitution
  - HTML sanitization
         ↓
Queue Management:
  - Add to queue if SendGrid fails
  - Retry logic (3x attempts)
  - Logging & Monitoring
         ↓
Delivery:
  - Send via SMTP/SendGrid
  - Track delivery status
  - Log bounce/open events
```

### 3. **Real-time Notifications (Socket.io)**

```
Server Events:
  └─ order_created
  └─ order_status_changed
  └─ new_message
  └─ product_available
  └─ dispute_notification
  └─ admin_alert
         ↓
Client Listens:
  - socket.on('order_created')
  - socket.on('order_status_changed')
  - socket.on('new_message')
         ↓
Update UI:
  - Show toast notification
  - Update dashboard counters
  - Refresh relevant data
  - Play notification sound
```

---

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────┐
│          SECURITY LAYERS                            │
├─────────────────────────────────────────────────────┤
│                                                     │
│  1️⃣ NETWORK LEVEL                                 │
│  ├─ HTTPS/TLS Encryption                           │
│  ├─ CORS Protection                                │
│  ├─ Rate Limiting                                  │
│  └─ DDoS Protection                                │
│                                                     │
│  2️⃣ APPLICATION LEVEL                             │
│  ├─ JWT Authentication                             │
│  ├─ 2FA (Email OTP)                                │
│  ├─ Password Hashing (bcrypt)                      │
│  ├─ Input Validation & Sanitization                │
│  ├─ SQL Injection Prevention (Parameterized)       │
│  └─ XSS Protection                                 │
│                                                     │
│  3️⃣ DATABASE LEVEL                                │
│  ├─ Connection Pool Limits                         │
│  ├─ Query Timeouts                                 │
│  ├─ Audit Logging                                  │
│  ├─ Soft Deletes (not hard deletes)               │
│  └─ Encrypted Sensitive Fields                     │
│                                                     │
│  4️⃣ API LEVEL                                     │
│  ├─ Request/Response Signing (HMAC-SHA256)        │
│  ├─ Request Throttling                             │
│  ├─ API Key Rotation                               │
│  └─ Endpoint Versioning (/api/v1/*, /api/v2/*)   │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📈 Performance & Scalability

### Caching Strategy

```
┌─────────────────────────────────────┐
│      MULTI-LEVEL CACHING            │
├─────────────────────────────────────┤
│                                     │
│  L1: Browser Cache                  │
│  ├─ Static files (images, JS, CSS)  │
│  ├─ Service Workers                 │
│  └─ IndexedDB (large datasets)      │
│                                     │
│  L2: HTTP Cache                     │
│  ├─ Cache-Control headers           │
│  ├─ ETags                           │
│  └─ Last-Modified                   │
│                                     │
│  L3: Redis Cache (Backend)          │
│  ├─ Product listings (1h TTL)       │
│  ├─ User sessions (24h TTL)         │
│  ├─ Chatbot responses (1h TTL)      │
│  └─ Dashboard stats (5m TTL)        │
│                                     │
│  L4: Database Query Cache           │
│  ├─ Connection pooling              │
│  ├─ Query result caching            │
│  └─ Index optimization              │
│                                     │
└─────────────────────────────────────┘
```

### Database Optimization

- **Connection Pooling**: Max 10 connections
- **Indexed Columns**: email, shop_id, created_at, status
- **Query Optimization**: EXPLAIN ANALYZE for slow queries
- **Pagination**: Limit results to 50 per page
- **Eager Loading**: Join related tables to reduce queries

---

## 🚀 Deployment Architecture

```
┌────────────────────────────────────────────────┐
│           DEVELOPMENT ENVIRONMENT              │
├────────────────────────────────────────────────┤
│                                                │
│  Frontend: http://localhost:3000 (Next.js dev)│
│  Backend:  http://localhost:4001 (Express)    │
│  Database: localhost:3306 (MySQL local)       │
│  Redis:    localhost:6379 (Cache)             │
│  AI:       http://localhost:5000 (Flask)      │
│                                                │
└────────────────────────────────────────────────┘

┌────────────────────────────────────────────────┐
│            PRODUCTION ENVIRONMENT              │
├────────────────────────────────────────────────┤
│                                                │
│  Frontend:                                     │
│  ├─ Deployed to Vercel / AWS S3 + CloudFront │
│  ├─ CDN for static assets                      │
│  └─ Auto-scaling                               │
│                                                │
│  Backend:                                      │
│  ├─ Deployed to AWS EC2 / Heroku               │
│  ├─ Docker containers                          │
│  ├─ Auto-scaling groups                        │
│  └─ Load balancer                              │
│                                                │
│  Database:                                     │
│  ├─ AWS RDS MySQL                              │
│  ├─ Multi-AZ for redundancy                    │
│  ├─ Daily backups                              │
│  └─ Point-in-time restore                      │
│                                                │
│  Redis:                                        │
│  ├─ AWS ElastiCache                            │
│  ├─ Redis Cluster                              │
│  ├─ Replication & failover                     │
│  └─ 99.99% SLA                                 │
│                                                │
└────────────────────────────────────────────────┘
```

---

## 📊 Architecture Summary

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Frontend** | Next.js | 16.2.6 | Web UI (SSR/CSR) |
| **Backend** | Express.js | 4.x | REST API Server |
| **Database** | MySQL | 8.0+ | Data persistence |
| **Cache** | Redis | 7.x | Response caching |
| **AI** | Groq (Llama) | 70b | Chatbot intelligence |
| **Auth** | JWT + 2FA | - | Security |
| **Real-time** | Socket.io | 4.x | Live notifications |
| **Email** | SendGrid/SMTP | - | Email service |
| **File Storage** | Local/S3 | - | File management |
| **Monitoring** | Sentry | - | Error tracking |

---

## ✨ Key Architectural Patterns

1. **MVC Pattern** → Controllers, Services, Models separation
2. **REST API Design** → Standard HTTP methods & status codes
3. **JWT Authentication** → Stateless auth with token refresh
4. **2FA Protection** → Email-based OTP verification
5. **Caching Layers** → Multi-level caching for performance
6. **Real-time Updates** → WebSocket for live features
7. **Error Handling** → Global error handler middleware
8. **Audit Logging** → Track all user actions
9. **Role-Based Access** → RBAC for authorization
10. **Soft Deletes** → Data preservation & recovery

---

**Architecture Version**: 2.0  
**Last Updated**: 2026-06-18  
**Status**: ✅ Fully Documented
