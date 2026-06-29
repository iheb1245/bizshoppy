# Analyse: Comment les Commandes sont Créées et Comment Shop_ID est Assigné

## 📋 Résumé

Il existe **deux chemins pour créer une commande**, avec des logiques différentes pour assigner le `shop_id` aux `customer_order_items`:

1. **Commande Multi-Vendeur (depuis le panier)** - PROBLÈME IDENTIFIÉ
2. **Commande Directe (d'un produit seul)** - FONCTIONNE CORRECTEMENT

---

## 🔍 1. Endpoints de Création de Commande

### Route: [routes/orders.js](routes/orders.js)
```javascript
// Create order (checkout)
router.post('/checkout', authMiddleware, OrderController.checkout);

// Create order directly from product
router.post('/direct', authMiddleware, OrderController.createDirectOrder);
```

### Route: [routes/customer-orders.js](routes/customer-orders.js)
```javascript
// POST /api/customer-orders/guest/checkout
// Créer une commande depuis le panier (MULTI-SHOP) pour un client non authentifié
router.post('/guest/checkout', CustomerOrdersController.guestCheckout);

// POST /api/customer-orders/checkout
// Créer une commande depuis le panier (MULTI-SHOP) pour l'utilisateur authentifié
router.post('/checkout', authMiddleware, CustomerOrdersController.checkout);
```

---

## 📌 2. Flux Détaillé: Commande Multi-Vendeur

### Endpoint: `POST /api/customer-orders/checkout`

**Contrôleur:** `controllers/CartController` (pour ajouter au panier)
**Service:** `services/customerOrders.js` → `CustomerOrdersService.createOrderFromCart()`

### Étape 1: Récupérer les Items du Panier
[services/customerOrders.js](services/customerOrders.js) lignes 45-82:
```javascript
if (cartItems && Array.isArray(cartItems) && cartItems.length > 0) {
  console.log('✅ Using cart items from frontend');
  items = cartItems;
} else {
  // Read from database cart
  const cartRes = await db.query(
    'SELECT id, total_items, total_price FROM carts WHERE customer_email = ?',
    [customerEmail]
  );
  
  // Get cart items
  const itemsRes = await db.query(
    'SELECT * FROM cart_items WHERE cart_id = ?',
    [cart.id]
  );
  items = itemsRes.rows || [];
}
```

**PROBLÈME:** Les `cart_items` sélectionnées par `SELECT *` vont inclure `shop_id`, mais ce `shop_id` peut être:
- **NULL** (si CartService.addItem l'a inséré sans shop_id)
- **1** (hardcodé, si CartModel.addItem l'a inséré)

### Étape 2: Créer la Commande
[services/customerOrders.js](services/customerOrders.js) lignes 83-101:
```javascript
const orderNumber = `BIZ-${Date.now()}-${Math.random().toString(36).substr(2, 9).toUpperCase()}`;
const insertRes = await db.query(
  `INSERT INTO customer_orders (
    order_number, customer_email, customer_name, customer_phone,
    shipping_address, shipping_city, shipping_postal_code, shipping_country,
    total_amount, total_items, payment_method, notes
  ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
  [orderNumber, email, customer_name, customer_phone, 
   shipping_address, shipping_city, shipping_postal_code, shipping_country,
   totalPrice, totalItems, payment_method, notes]
);
const orderId = insertRes.insertId;
```

**Note:** La commande elle-même n'a pas de `shop_id` car c'est multi-vendeur.

### Étape 3: Créer les Items de Commande (ASSIGNATION DU SHOP_ID)
[services/customerOrders.js](services/customerOrders.js) lignes 104-119:
```javascript
const vendorMap = {}; // shop_id -> vendor details

for (const item of items) {
  await db.query(
    `INSERT INTO customer_order_items (
      order_id, shop_id, product_id, product_name, quantity, unit_price, total_price
    ) VALUES (?, ?, ?, ?, ?, ?, ?)`,
    [
      orderId,
      item.shop_id,  // ← ASSIGNATION DU SHOP_ID ICI
      item.product_id,
      item.product_name || 'Product',
      item.quantity,
      item.unit_price,
      item.total_price
    ]
  );
  // ... créer les notifications pour les vendeurs
}
```

**✅ Le shop_id est assigné depuis `item.shop_id` (venant de cart_items)**

---

## ⚠️ 3. LE PROBLÈME: Cart Items Sans Shop_ID

### Problème 1: CartService.addItem ne sauvegarde pas le shop_id

[services/cart.js](services/cart.js) ligne 154:
```javascript
// Add new item
const result = await db.query(
  'INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)',
  [cartId, productId, quantity]
);
```

**Problème:** Seulement 3 colonnes: `cart_id`, `product_id`, `quantity`  
**Manque:** `shop_id` n'est PAS inséré = **shop_id sera NULL dans cart_items**

### Problème 2: CartModel.addItem fixe le shop_id à 1 (hardcodé)

[models/Cart.js](models/Cart.js) ligne 94:
```javascript
await db.query(
  `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
   VALUES (?, ?, ?, ?, ?, ?)`,
  [cartId, productId, 1, quantity, unitPrice, totalPrice]
  //                   ^ HARDCODÉ À 1 - PROBLÈME!
);
```

**Problème:** Tous les articles du panier reçoivent `shop_id=1`  
**Impact:** Pour un système multi-vendeur, tous les produits sont considérés comme venant du vendeur avec `shop_id=1`

### Problème 3: La logique d'ajout au panier n'utilise pas le shop_id du produit

Le produit a un `shop_id`, mais il n'est jamais récupéré:

[services/cart.js](services/cart.js) ligne 143-150:
```javascript
// Verify product exists and is available
const product = await ProductModel.findById(productId);
if (!product) {
  throw new NotFoundError('Product not found');
}

if (product.status !== 'active') {
  throw new ValidationError('Product is not available');
}
```

**Manque:** Le code ne récupère pas `product.shop_id`

---

## ✅ 4. Flux Correct: Commande Directe

### Endpoint: `POST /api/orders/direct`

**Service:** [services/order.js](services/order.js) → `OrderService.createDirectOrder()`

### Étape 1: Récupérer le Produit AVEC son shop_id

[services/order.js](services/order.js) ligne 175-176:
```javascript
const productResult = await db.query(
  'SELECT id, shop_id, name, price, stock_quantity FROM products WHERE id = ?',
  [productId]
);
// ✅ Récupère explicitement le shop_id du produit
```

### Étape 2: Créer la Commande AVEC le shop_id du produit

[services/order.js](services/order.js) ligne 198-208:
```javascript
// Create order
const orderQuery = `
  INSERT INTO orders (order_number, customer_id, shop_id, customer_name, 
                      customer_phone, total_amount, status)
  VALUES (?, ?, ?, ?, ?, ?, 'pending')
`;

const [orderResult] = await connection.query(
  orderQuery,
  [orderNumber, customerId, product.shop_id, orderData.customer_name, 
   orderData.customer_phone, totalAmount]
);
// ✅ Assigne shop_id = product.shop_id
```

### Étape 3: Créer les Items de Commande SANS shop_id dans order_items

[services/order.js](services/order.js) ligne 210-216:
```javascript
// Create order item (NOTE: pas de shop_id ici, car il est dans l'ordre)
await connection.query(
  `INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price, total_price)
   VALUES (?, ?, ?, ?, ?, ?)`,
  [orderId, productId, product.name, quantity, product.price, totalAmount]
);
```

**Note:** La table `order_items` n'a pas de `shop_id` car la commande elle-même a un `shop_id`

---

## 📊 5. Structure des Tables

### Table: `cart_items`
```sql
CREATE TABLE IF NOT EXISTS cart_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  cart_id VARCHAR(36) NOT NULL,
  product_id INT NOT NULL,
  shop_id INT NOT NULL,           -- ← DOIT être rempli avec product.shop_id
  quantity INT DEFAULT 1,
  unit_price DECIMAL(12, 2) NOT NULL,
  total_price DECIMAL(12, 2) NOT NULL,
  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  FOREIGN KEY (cart_id) REFERENCES carts(id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE,
  INDEX (cart_id),
  INDEX (product_id)
);
```

### Table: `customer_order_items`
```sql
CREATE TABLE IF NOT EXISTS customer_order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  shop_id INT NOT NULL,           -- ← Source: item.shop_id depuis cart_items
  product_id INT NOT NULL,
  product_name VARCHAR(255) NOT NULL,
  quantity INT DEFAULT 1,
  unit_price DECIMAL(12, 2) NOT NULL,
  total_price DECIMAL(12, 2) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  
  FOREIGN KEY (order_id) REFERENCES customer_orders(id) ON DELETE CASCADE,
  FOREIGN KEY (shop_id) REFERENCES shops(id),
  FOREIGN KEY (product_id) REFERENCES products(id),
  INDEX (order_id),
  INDEX (shop_id)
);
```

---

## 🚨 6. Conséquences du Problème

### Scénario: Client achète depuis 2 vendeurs

**Attendu:**
- Panier contient: Produit A (shop_id=5) + Produit B (shop_id=7)
- Commande créée avec 2 items:
  - `customer_order_items` avec shop_id=5 (pour vendeur A)
  - `customer_order_items` avec shop_id=7 (pour vendeur B)

**Actuel (avec le bug):**
- Panier contient: Produit A (cart_item.shop_id=NULL ou 1) + Produit B (cart_item.shop_id=NULL ou 1)
- Commande créée avec 2 items:
  - `customer_order_items` avec shop_id=NULL ou 1
  - `customer_order_items` avec shop_id=NULL ou 1
- **Tous les vendeurs sauf celui avec shop_id=1 ne reçoivent PAS les notifications!**

---

## 🔧 7. Solutions Possibles

### Option 1: Fixer CartService.addItem (Recommandé)
Modifier le service pour récupérer et insérer le `shop_id` du produit:

```javascript
// Dans CartService.addItem
const product = await ProductModel.findById(productId);
// ... validation du produit ...

const result = await db.query(
  'INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?, ?)',
  [cartId, productId, product.shop_id, quantity, product.price, product.price * quantity]
);
```

### Option 2: Utiliser CartModel.addItem et fixer le hardcoding
Modifier le modèle pour utiliser `product.shop_id` au lieu de `1`:

```javascript
// Dans CartModel.addItem - Passer le shop_id en paramètre
static async addItem(cartId, productId, quantity, unitPrice, shopId) {
  // ...
  await db.query(
    `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
     VALUES (?, ?, ?, ?, ?, ?)`,
    [cartId, productId, shopId, quantity, unitPrice, totalPrice]
  );
}
```

### Option 3: Enrichir les items lors de la récupération
Quand on lit les `cart_items`, joindre la table `products` pour récupérer le `shop_id` correct:

```javascript
// Dans customerOrders.js - Avant de créer les commandes
const itemsRes = await db.query(`
  SELECT ci.*, p.shop_id as product_shop_id
  FROM cart_items ci
  JOIN products p ON ci.product_id = p.id
  WHERE ci.cart_id = ?
`, [cart.id]);

// Puis utiliser product_shop_id au lieu de item.shop_id
for (const item of items) {
  await db.query(
    `INSERT INTO customer_order_items (
      order_id, shop_id, product_id, product_name, quantity, unit_price, total_price
    ) VALUES (?, ?, ?, ?, ?, ?, ?)`,
    [
      orderId,
      item.product_shop_id,  // ← Depuis le produit, pas du panier
      item.product_id,
      // ...
    ]
  );
}
```

---

## 📝 Fichiers Affectés

1. **services/cart.js** - CartService.addItem (ligne 154) - PROBLÈME
2. **models/Cart.js** - CartModel.addItem (ligne 94) - PROBLÈME  
3. **services/customerOrders.js** - createOrderFromCart (lignes 104-119) - DÉPEND des données défectueuses
4. **services/order.js** - createDirectOrder (FONCTIONNE CORRECTEMENT - exemple)

---

## ✅ Vérification

Pour vérifier le problème en production:

```sql
-- Vérifier si cart_items a des NULL ou des 1
SELECT 
  ci.id, 
  ci.product_id, 
  ci.shop_id, 
  p.shop_id as correct_shop_id,
  CASE 
    WHEN ci.shop_id IS NULL THEN 'NULL - PROBLÈME'
    WHEN ci.shop_id = 1 AND p.shop_id != 1 THEN 'HARDCODÉ À 1 - PROBLÈME'
    WHEN ci.shop_id = p.shop_id THEN 'OK'
    ELSE 'MISMATCH'
  END as status
FROM cart_items ci
JOIN products p ON ci.product_id = p.id
LIMIT 20;
```
