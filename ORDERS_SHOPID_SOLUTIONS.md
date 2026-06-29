# Solutions: Comment Fixer le Bug du Shop_ID

## 🎯 Résumé du Problème

**Cause Racine:** Le `shop_id` n'est pas correctement transféré du produit vers les `cart_items`, puis vers les `customer_order_items`.

**Impact:** Les commandes multi-vendeur ne sont pas routées aux bons vendeurs.

---

## 🔧 Solution Recommandée #1: Fixer CartService.addItem (MEILLEURE)

Modifiez le service pour récupérer et insérer le `shop_id` du produit.

### Changement dans: `services/cart.js`

**Avant (PROBLÉMATIQUE):**
```javascript
} else {
  // Add new item
  const result = await db.query(
    'INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)',
    [cartId, productId, quantity]
  );
```

**Après (CORRIGÉ):**
```javascript
} else {
  // Add new item
  // ✅ Récupère le shop_id du produit
  const result = await db.query(
    `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
     VALUES (?, ?, ?, ?, ?, ?)`,
    [cartId, productId, product.shop_id, quantity, product.price, quantity * product.price]
  );
```

### Code complet corrigé:

```javascript
/**
 * Add item to cart
 * @param {number} cartId - Cart ID
 * @param {number} productId - Product ID
 * @param {number} quantity - Quantity to add
 * @param {number} customerId - Customer ID (for authorization)
 * @returns {Object} Updated cart item
 */
static async addItem(cartId, productId, quantity, customerId) {
  if (!cartId || !productId || !quantity) {
    throw new ValidationError('Cart ID, product ID, and quantity are required');
  }

  if (quantity <= 0) {
    throw new ValidationError('Quantity must be greater than 0');
  }

  // Verify cart ownership
  const cart = await CartModel.findById(cartId);
  if (!cart) {
    throw new NotFoundError('Cart not found');
  }

  if (cart.customer_id !== customerId) {
    throw new AuthorizationError('Access denied: Cart does not belong to user');
  }

  // Verify product exists and is available
  const product = await ProductModel.findById(productId);
  if (!product) {
    throw new NotFoundError('Product not found');
  }

  if (product.status !== 'active') {
    throw new ValidationError('Product is not available');
  }

  if (product.stock < quantity) {
    throw new ValidationError('Insufficient stock');
  }

  // Check if item already exists in cart
  const existingItem = await db.query(
    'SELECT id, quantity FROM cart_items WHERE cart_id = ? AND product_id = ?',
    [cartId, productId]
  );

  let cartItem;
  if (existingItem.rows.length > 0) {
    // Update existing item
    const newQuantity = existingItem.rows[0].quantity + quantity;
    await db.query(
      'UPDATE cart_items SET quantity = ?, total_price = total_price + ? WHERE id = ?',
      [newQuantity, quantity * product.price, existingItem.rows[0].id]
    );

    cartItem = await db.query(
      'SELECT * FROM cart_items WHERE id = ?',
      [existingItem.rows[0].id]
    );
    cartItem = cartItem.rows[0];
  } else {
    // Add new item
    // ✅ CORRIGÉ: Inclut product.shop_id
    const result = await db.query(
      `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
       VALUES (?, ?, ?, ?, ?, ?)`,
      [cartId, productId, product.shop_id, quantity, product.price, quantity * product.price]
    );

    cartItem = await db.query(
      'SELECT * FROM cart_items WHERE id = ?',
      [result.insertId]
    );
    cartItem = cartItem.rows[0];
  }

  // Log audit
  try {
    await AuditModel.log(
      'Cart Item Added',
      `customer-${customerId}`,
      { 
        cartId, 
        productId, 
        quantity, 
        cartItemId: cartItem.id,
        shopId: product.shop_id  // ✅ Log le shop_id aussi
      }
    );
  } catch (auditError) {
    console.error('Audit log error:', auditError);
  }

  return cartItem;
}
```

---

## 🔧 Solution Recommandée #2: Enrichir lors de la Récupération

Si vous ne voulez pas modifier CartService, enrichissez les items lors de la création de la commande.

### Changement dans: `services/customerOrders.js`

**Avant (PROBLÉMATIQUE):**
```javascript
} else {
  console.log('📊 Reading from database cart');
  // Otherwise, read from database cart
  const cartRes = await db.query(
    'SELECT id, total_items, total_price FROM carts WHERE customer_email = ?',
    [customerEmail]
  );

  const cart = cartRes.rows[0];

  // Get cart items
  const itemsRes = await db.query(
    'SELECT * FROM cart_items WHERE cart_id = ?',
    [cart.id]
  );

  items = itemsRes.rows || [];
}
```

**Après (CORRIGÉ):**
```javascript
} else {
  console.log('📊 Reading from database cart');
  // Otherwise, read from database cart
  const cartRes = await db.query(
    'SELECT id, total_items, total_price FROM carts WHERE customer_email = ?',
    [customerEmail]
  );

  const cart = cartRes.rows[0];

  // Get cart items WITH product shop_id (JOIN to products table)
  // ✅ CORRIGÉ: Récupère le shop_id depuis le produit
  const itemsRes = await db.query(
    `SELECT 
      ci.*,
      p.shop_id as product_shop_id
    FROM cart_items ci
    JOIN products p ON ci.product_id = p.id
    WHERE ci.cart_id = ?`,
    [cart.id]
  );

  items = itemsRes.rows || [];
  
  // Enrichir les items avec le shop_id correct
  items = items.map(item => ({
    ...item,
    shop_id: item.product_shop_id || item.shop_id  // ✅ Préférer le shop_id du produit
  }));
}
```

**Puis lors de la création des items de commande:**
```javascript
for (const item of items) {
  await db.query(
    `INSERT INTO customer_order_items (
      order_id, shop_id, product_id, product_name, quantity, unit_price, total_price
    ) VALUES (?, ?, ?, ?, ?, ?, ?)`,
    [
      orderId,
      item.product_shop_id || item.shop_id,  // ✅ Utilise le shop_id du produit
      item.product_id,
      item.product_name || 'Product',
      item.quantity,
      item.unit_price,
      item.total_price
    ]
  );
  // ...
}
```

---

## 🔧 Solution Alternative #3: Fixer CartModel.addItem

Si CartModel.addItem est utilisé quelque part, corrigez le hardcoding du shop_id.

### Changement dans: `models/Cart.js`

**Avant (PROBLÉMATIQUE):**
```javascript
static async addItem(cartId, productId, quantity, unitPrice) {
  // ...
  } else {
    // Add new item
    await db.query(
      `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
       VALUES (?, ?, ?, ?, ?, ?)`,
      [cartId, productId, 1, quantity, unitPrice, totalPrice]  // ← 1 est hardcodé!
    );
  }
}
```

**Après (CORRIGÉ):**
```javascript
static async addItem(cartId, productId, quantity, unitPrice, shopId) {
  // ...
  } else {
    // Add new item
    // ✅ CORRIGÉ: Utilise le shopId passé en paramètre
    await db.query(
      `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
       VALUES (?, ?, ?, ?, ?, ?)`,
      [cartId, productId, shopId, quantity, unitPrice, totalPrice]
    );
  }
}
```

---

## ✅ Processus de Déploiement

### 1. Appliquer la Solution #1 (RECOMMANDÉE)

**Fichier à modifier:** `services/cart.js`

```bash
# Backup du fichier
cp services/cart.js services/cart.js.backup

# Appliquer les changements
# ... éditer le fichier ...
```

### 2. Tester les Changements

**Test 1: Ajouter un produit au panier**
```bash
curl -X POST http://localhost:3000/api/carts/{cart_id}/items \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 123,
    "quantity": 1
  }'
```

**Vérifier que le cart_items a le bon shop_id:**
```sql
SELECT 
  ci.id, 
  ci.product_id, 
  ci.shop_id, 
  p.shop_id as product_shop_id
FROM cart_items ci
JOIN products p ON ci.product_id = p.id
WHERE ci.cart_id = '{cart_id}'
ORDER BY ci.id DESC LIMIT 5;
```

**Test 2: Créer une commande multi-vendeur**
```bash
curl -X POST http://localhost:3000/api/customer-orders/checkout \
  -H "Content-Type: application/json" \
  -d '{
    "customer_email": "test@example.com",
    "customer_name": "Test User",
    "customer_phone": "+216 98 123 456",
    "shipping_address": "123 Main St",
    "shipping_city": "Tunis",
    "shipping_postal_code": "1000",
    "shipping_country": "Tunisia",
    "payment_method": "credit_card"
  }'
```

**Vérifier que les customer_order_items ont les bons shop_ids:**
```sql
SELECT 
  coi.id, 
  coi.order_id, 
  coi.shop_id, 
  coi.product_id,
  p.shop_id as product_shop_id
FROM customer_order_items coi
JOIN products p ON coi.product_id = p.id
WHERE coi.order_id = {order_id}
ORDER BY coi.id;
```

**Vérifier que les notifications ont été créées pour TOUS les vendeurs:**
```sql
SELECT 
  n.id,
  n.user_id,
  n.title,
  n.data,
  u.email
FROM notifications n
JOIN users u ON n.user_id = u.id
WHERE n.data LIKE '%order_id%'
ORDER BY n.created_at DESC LIMIT 10;
```

### 3. Validation en Production

**Vérifier l'intégrité historique:**
```sql
-- Compter les customer_order_items avec shop_id=1 vs autres
SELECT 
  shop_id,
  COUNT(*) as count
FROM customer_order_items
GROUP BY shop_id
ORDER BY shop_id;
```

**Si des items ont shop_id incorrects:**
```sql
-- Fixer les items existants si nécessaire
UPDATE customer_order_items coi
JOIN products p ON coi.product_id = p.id
SET coi.shop_id = p.shop_id
WHERE coi.shop_id = 1 AND p.shop_id != 1;
```

---

## 📋 Checklist de Correction

- [ ] Modifier `services/cart.js` - addItem() pour inclure `product.shop_id`
- [ ] Modifier la mise à jour existante: `UPDATE cart_items` aussi
- [ ] Modifier le log audit pour inclure le `shopId`
- [ ] Tester l'ajout d'un produit au panier
- [ ] Vérifier que `cart_items.shop_id` est correct
- [ ] Tester la création d'une commande multi-vendeur
- [ ] Vérifier que `customer_order_items.shop_id` est correct
- [ ] Vérifier que les notifications vont aux bons vendeurs
- [ ] Exécuter les requêtes SQL de validation
- [ ] Corriger les données historiques si nécessaire (UPDATE query)
- [ ] Déployer en production
- [ ] Monitorer les notifications reçues par les vendeurs

---

## 🔍 SQL de Vérification Post-Déploiement

```sql
-- 1. Vérifier que tous les cart_items ont un shop_id valide
SELECT 
  CASE 
    WHEN ci.shop_id IS NULL THEN 'NULL'
    WHEN ci.shop_id = 0 THEN 'ZERO'
    WHEN ci.shop_id != p.shop_id THEN 'MISMATCH'
    ELSE 'OK'
  END as issue,
  COUNT(*) as count
FROM cart_items ci
LEFT JOIN products p ON ci.product_id = p.id
GROUP BY issue;

-- 2. Vérifier que tous les customer_order_items ont un shop_id valide
SELECT 
  CASE 
    WHEN coi.shop_id IS NULL THEN 'NULL'
    WHEN coi.shop_id = 0 THEN 'ZERO'
    WHEN coi.shop_id != p.shop_id THEN 'MISMATCH'
    ELSE 'OK'
  END as issue,
  COUNT(*) as count
FROM customer_order_items coi
LEFT JOIN products p ON coi.product_id = p.id
GROUP BY issue;

-- 3. Compter les notifications par vendeur
SELECT 
  JSON_EXTRACT(data, '$.shop_id') as shop_id,
  COUNT(*) as notification_count
FROM notifications
WHERE type = 'order_received'
GROUP BY JSON_EXTRACT(data, '$.shop_id')
ORDER BY notification_count DESC;

-- 4. Vérifier les commandes avec plusieurs vendeurs (multi-shop)
SELECT 
  co.id as order_id,
  co.customer_email,
  COUNT(DISTINCT coi.shop_id) as vendor_count,
  GROUP_CONCAT(DISTINCT CONCAT(s.id, ':', s.name)) as vendors
FROM customer_orders co
JOIN customer_order_items coi ON co.id = coi.order_id
LEFT JOIN shops s ON coi.shop_id = s.id
GROUP BY co.id
HAVING vendor_count > 1
LIMIT 10;
```

---

## 💡 Notes de Prévention Futur

1. **Toujours valider les clés étrangères** lors de l'ajout d'items
2. **Utiliser les JOINs** pour enrichir les données avec les bonnes relations
3. **Eviter les hardcoding** de valeurs (comme shop_id = 1)
4. **Logger les shop_ids** dans les audits pour tracer les bugs
5. **Tester les commandes multi-vendeur** dans chaque environnement
6. **Monitorer les notifications** par vendeur régulièrement
