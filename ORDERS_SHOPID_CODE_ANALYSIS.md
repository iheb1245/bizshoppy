# Code: Création de Commandes et Assignation du Shop_ID

## 1. COMMANDE MULTI-VENDEUR (Depuis le Panier)

### ✅ Endpoint: POST /api/customer-orders/checkout
**File:** `services/customerOrders.js`  
**Fonction:** `createOrderFromCart()`

```javascript
/**
 * Create order from cart
 * @param {string} customerEmail - Customer email
 * @param {Object} orderData - Order data
 * @param {Array} cartItems - Cart items (optional)
 * @param {number|null} userId - User ID for authenticated customers (optional, null for guest)
 * @returns {Promise<Object>} Order details
 */
static async createOrderFromCart(customerEmail, orderData, cartItems = null, userId = null) {
  console.log('📝 [createOrderFromCart] Starting with customerEmail:', customerEmail);
  
  const {
    customer_email: customer_email_data,
    customer_name,
    customer_phone,
    shipping_address,
    shipping_city,
    shipping_postal_code,
    shipping_country,
    payment_method,
    notes
  } = orderData;
  
  const email = customerEmail || customer_email_data;

  let items = [];
  let totalPrice = 0;
  let totalItems = 0;

  // =====================================================
  // ÉTAPE 1: RÉCUPÉRER LES ITEMS DU PANIER
  // =====================================================
  if (cartItems && Array.isArray(cartItems) && cartItems.length > 0) {
    console.log('✅ Using cart items from frontend');
    items = cartItems;
    totalItems = items.reduce((sum, item) => sum + item.quantity, 0);
    totalPrice = items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
  } else {
    console.log('📊 Reading from database cart');
    // Read from database cart
    const cartRes = await db.query(
      'SELECT id, total_items, total_price FROM carts WHERE customer_email = ?',
      [customerEmail]
    );

    if (!cartRes.rows || !cartRes.rows.length) {
      throw new NotFoundError('Cart not found');
    }

    const cart = cartRes.rows[0];

    if (cart.total_items === 0) {
      throw new ValidationError('Cart is empty');
    }

    // Get cart items  
    const itemsRes = await db.query(
      'SELECT * FROM cart_items WHERE cart_id = ?',
      [cart.id]
    );

    items = itemsRes.rows || [];
    totalItems = cart.total_items;
    totalPrice = cart.total_price;
  }

  if (items.length === 0) {
    throw new ValidationError('No items in cart');
  }

  // =====================================================
  // ÉTAPE 2: CRÉER LA COMMANDE (sans shop_id)
  // =====================================================
  const orderNumber = `BIZ-${Date.now()}-${Math.random().toString(36).substr(2, 9).toUpperCase()}`;
  const insertRes = await db.query(
    `INSERT INTO customer_orders (
      order_number, customer_email, customer_name, customer_phone,
      shipping_address, shipping_city, shipping_postal_code, shipping_country,
      total_amount, total_items, payment_method, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [
      orderNumber,
      email,
      customer_name,
      customer_phone,
      shipping_address,
      shipping_city,
      shipping_postal_code,
      shipping_country,
      totalPrice,
      totalItems,
      payment_method || 'credit_card',
      notes
    ]
  );

  const orderId = insertRes.insertId;

  // =====================================================
  // ÉTAPE 3: CRÉER LES ITEMS DE COMMANDE
  // ⚠️ ASSIGNATION DU SHOP_ID - RÉCUPÉRÉ DE item.shop_id
  // =====================================================
  const vendorMap = {}; // shop_id -> vendor details
  
  for (const item of items) {
    // ⚠️ PROBLÈME ICI: item.shop_id peut être NULL ou 1 (hardcodé)
    // Au lieu du vrai shop_id du produit
    await db.query(
      `INSERT INTO customer_order_items (
        order_id, shop_id, product_id, product_name, quantity, unit_price, total_price
      ) VALUES (?, ?, ?, ?, ?, ?, ?)`,
      [
        orderId,
        item.shop_id,  // ← SOURCE DU PROBLÈME: vient de cart_items qui n'est pas correct
        item.product_id,
        item.product_name || 'Product',
        item.quantity,
        item.unit_price,
        item.total_price
      ]
    );

    // Collect vendor info for notifications
    if (!vendorMap[item.shop_id]) {
      vendorMap[item.shop_id] = {
        shop_id: item.shop_id,
        items: [],
        total: 0
      };
    }
    vendorMap[item.shop_id].items.push({
      product_id: item.product_id,
      product_name: item.product_name || 'Product',
      quantity: item.quantity,
      unit_price: item.unit_price,
      total_price: item.total_price
    });
    vendorMap[item.shop_id].total += item.total_price;
  }

  // Create notifications for each vendor
  for (const shopId of Object.keys(vendorMap)) {
    const vendorInfo = vendorMap[shopId];
    
    // Get shop owner (vendor) details
    const shopRes = await db.query(
      'SELECT owner_id, name as shop_name FROM shops WHERE id = ?',
      [shopId]
    );

    if (shopRes.rows && shopRes.rows.length > 0) {
      const shop = shopRes.rows[0];
      const ownerId = shop.owner_id;
      
      if (ownerId) {
        // Create notification for the vendor
        const notificationTitle = `Nouvelle commande reçue - Commande #${orderId}`;
        const notificationMessage = `
Vous avez reçu une nouvelle commande!

Détails:
- Client: ${customer_name}
- Email: ${email}
- Téléphone: ${customer_phone}
- Adresse de livraison: ${shipping_address}, ${shipping_city} ${shipping_postal_code}
- Nombre de produits: ${vendorInfo.items.length}
- Montant: ${vendorInfo.total.toFixed(2)} DT
- Méthode de paiement: ${payment_method || 'Carte bancaire'}

Produits commandés:
${vendorInfo.items.map(item => `- ${item.product_name} (x${item.quantity}): ${item.total_price.toFixed(2)} DT`).join('\n')}

Cliquez sur cette notification pour voir plus de détails.
        `;

        const notificationData = {
          order_id: orderId,
          shop_id: shopId,
          shop_name: shop.shop_name,
          customer_name,
          customer_email: email,
          customer_phone,
          shipping_address,
          shipping_city,
          shipping_postal_code,
          items: vendorInfo.items,
          total_amount: vendorInfo.total,
          payment_method: payment_method || 'credit_card'
        };

        await db.query(
          `INSERT INTO notifications (
            user_id, type, title, message, data, priority, created_at, updated_at
          ) VALUES (?, ?, ?, ?, ?, ?, NOW(), NOW())`,
          [
            ownerId,
            'order_received',
            notificationTitle,
            notificationMessage,
            JSON.stringify(notificationData),
            'high'
          ]
        );
      }
    }
  }

  return {
    order_id: orderId,
    customer_email: customerEmail,
    total_amount: totalPrice,
    total_items: totalItems,
    payment_status: 'pending',
    shipping_status: 'pending',
    created_at: new Date().toISOString()
  };
}
```

---

## 2. PROBLÈME: Cart Items sans Shop_ID Correct

### ❌ CartService.addItem - N'insère pas le shop_id
**File:** `services/cart.js` (lignes 90-186)

```javascript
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
      'UPDATE cart_items SET quantity = ? WHERE id = ?',
      [newQuantity, existingItem.rows[0].id]
    );

    cartItem = await db.query(
      'SELECT * FROM cart_items WHERE id = ?',
      [existingItem.rows[0].id]
    );
    cartItem = cartItem.rows[0];
  } else {
    // Add new item
    // ❌ PROBLÈME: N'insère PAS le shop_id du produit!
    const result = await db.query(
      'INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)',
      [cartId, productId, quantity]
      // Manque: product.shop_id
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
      { cartId, productId, quantity, cartItemId: cartItem.id }
    );
  } catch (auditError) {
    console.error('Audit log error:', auditError);
  }

  return cartItem;
}
```

### ❌ CartModel.addItem - Fixe shop_id à 1
**File:** `models/Cart.js` (lignes 67-110)

```javascript
/**
 * Add item to cart
 */
static async addItem(cartId, productId, quantity, unitPrice) {
  // Check if item already exists
  const existingItem = await db.query(
    `SELECT id, quantity FROM cart_items WHERE cart_id=? AND product_id=?`,
    [cartId, productId]
  );

  const totalPrice = quantity * unitPrice;

  if (existingItem.rows.length > 0) {
    // Update existing item
    const newQuantity = existingItem.rows[0].quantity + quantity;
    const newTotalPrice = newQuantity * unitPrice;

    await db.query(
      `UPDATE cart_items SET quantity=?, total_price=? WHERE id=?`,
      [newQuantity, newTotalPrice, existingItem.rows[0].id]
    );
  } else {
    // Add new item
    await db.query(
      `INSERT INTO cart_items (cart_id, product_id, shop_id, quantity, unit_price, total_price) 
       VALUES (?, ?, ?, ?, ?, ?)`,
      [cartId, productId, 1, quantity, unitPrice, totalPrice]
      //                    ^ HARDCODÉ À 1 - C'EST LE PROBLÈME!
    );
  }

  // Update cart timestamp
  await db.query(
    'UPDATE carts SET updated_at=NOW() WHERE id=?',
    [cartId]
  );

  return this.findById(cartId);
}
```

---

## 3. ✅ CORRECT: Commande Directe

### ✅ Endpoint: POST /api/orders/direct
**File:** `services/order.js`  
**Fonction:** `createDirectOrder()`

```javascript
/**
 * Create order directly from a single product (without cart)
 * @param {number} productId - Product ID
 * @param {number} quantity - Quantity to order
 * @param {number} customerId - Customer ID
 * @param {Object} orderData - Order information
 * @returns {Object} Created order with items
 */
static async createDirectOrder(productId, quantity, customerId, orderData) {
  // Validate required fields for direct order
  const requiredFields = ['customer_name', 'customer_phone'];
  for (const field of requiredFields) {
    if (!orderData[field]) {
      throw new ValidationError(`${field} is required`);
    }
  }

  // =====================================================
  // ÉTAPE 1: RÉCUPÉRER LE PRODUIT AVEC SON SHOP_ID
  // ✅ Récupère explicitement le shop_id
  // =====================================================
  const productResult = await db.query(
    'SELECT id, shop_id, name, price, stock_quantity FROM products WHERE id = ?',
    [productId]
  );

  if (productResult.rows.length === 0) {
    throw new NotFoundError('Product not found');
  }

  const product = productResult.rows[0];

  // Check stock availability
  if (product.stock_quantity < quantity) {
    throw new ValidationError(`Insufficient stock. Available: ${product.stock_quantity}, Requested: ${quantity}`);
  }

  // Calculate total amount
  const totalAmount = product.price * quantity;

  // Start transaction
  const connection = await db.getConnection();
  await connection.beginTransaction();

  try {
    // Generate unique order number
    const orderNumber = `ORD-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

    // =====================================================
    // ÉTAPE 2: CRÉER LA COMMANDE AVEC LE SHOP_ID
    // ✅ Assigne shop_id = product.shop_id
    // =====================================================
    const orderQuery = `
      INSERT INTO orders (order_number, customer_id, shop_id, customer_name, customer_phone, total_amount, status)
      VALUES (?, ?, ?, ?, ?, ?, 'pending')
    `;

    const [orderResult] = await connection.query(
      orderQuery,
      [orderNumber, customerId, product.shop_id, orderData.customer_name, orderData.customer_phone, totalAmount]
      //                         ^^^^^^^^^^^^^^ ✅ Utilise le vrai shop_id du produit
    );

    const orderId = orderResult.insertId;

    // =====================================================
    // ÉTAPE 3: CRÉER L'ITEM DE COMMANDE
    // Note: order_items n'a pas de shop_id car c'est dans la commande
    // =====================================================
    await connection.query(
      `INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price, total_price)
       VALUES (?, ?, ?, ?, ?, ?)`,
      [orderId, productId, product.name, quantity, product.price, totalAmount]
    );

    // Update product stock
    await connection.query(
      'UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?',
      [quantity, productId]
    );

    // Commit transaction
    await connection.commit();

    // Get complete order
    const order = await this.getById(orderId, customerId);

    // Log audit
    try {
      await AuditModel.log(
        'Order Created From Direct Product',
        `customer-${customerId}`,
        {
          orderId,
          productId,
          productName: product.name,
          quantity,
          totalAmount,
          shopId: product.shop_id  // ✅ Le vrai shop_id est loggé
        }
      );
    } catch (auditError) {
      console.error('Audit log error:', auditError);
    }

    return order;

  } catch (error) {
    await connection.rollback();
    throw error;
  } finally {
    connection.release();
  }
}
```

---

## 4. TABLE STRUCTURES

### cart_items
```sql
CREATE TABLE IF NOT EXISTS cart_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  cart_id VARCHAR(36) NOT NULL,
  product_id INT NOT NULL,
  shop_id INT NOT NULL,           -- ← DOIT ÊTRE product.shop_id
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

### customer_order_items
```sql
CREATE TABLE IF NOT EXISTS customer_order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  shop_id INT NOT NULL,           -- ← VIENT DE item.shop_id (cart_items.shop_id)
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

### products
```sql
CREATE TABLE IF NOT EXISTS products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  shop_id INT NOT NULL,           -- ← SOURCE: Le vrai shop_id
  name VARCHAR(255) NOT NULL,
  description LONGTEXT,
  sku VARCHAR(50),
  price DECIMAL(12, 2) NOT NULL,
  discount_price DECIMAL(12, 2),
  stock_quantity INT DEFAULT 0,
  category VARCHAR(100),
  slug VARCHAR(255),
  image_url VARCHAR(500),
  rating DECIMAL(3, 2) DEFAULT 0,
  review_count INT DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  
  FOREIGN KEY (shop_id) REFERENCES shops(id) ON DELETE CASCADE,
  UNIQUE KEY unique_shop_sku (shop_id, sku),
  INDEX (shop_id),
  INDEX (category),
  INDEX (is_active),
  INDEX (rating),
  FULLTEXT INDEX (name, description)
);
```
