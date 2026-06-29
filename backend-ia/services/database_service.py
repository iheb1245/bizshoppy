"""
Database Service for BizShoppy AI Chatbot
Handles all MySQL database connections and queries
Fetches real-time data: stock, prices, order status, seller info
"""

import mysql.connector
from mysql.connector import Error
from config import get_config
import logging

logger = logging.getLogger(__name__)
config = get_config()

class DatabaseService:
    """Service to handle MySQL database interactions"""
    
    def __init__(self):
        """Initialize database connection pool"""
        self.connection = None
        self.connect()
    
    def connect(self):
        """
        Connect to MySQL database
        Uses configuration from environment variables
        """
        try:
            self.connection = mysql.connector.connect(
                host=config.DB_HOST or 'localhost',
                user=config.DB_USER or 'root',
                password=config.DB_PASSWORD,
                database=config.DB_NAME or 'bizshoppy',
                port=config.DB_PORT or 3306,
                autocommit=True
            )
            logger.info(f"✅ Connected to MySQL database: {config.DB_NAME}")
        except Error as e:
            logger.error(f"❌ Database connection error: {str(e)}")
            self.connection = None
    
    def reconnect(self):
        """Reconnect to database if connection is lost"""
        if self.connection is None or not self.connection.is_connected():
            self.connect()
    
    def get_product_by_id(self, product_id):
        """
        Get product details by ID with real-time stock and prices
        
        Args:
            product_id (int): Product ID
        
        Returns:
            dict: Product details or None
        """
        try:
            self.reconnect()
            if not self.connection or not self.connection.is_connected():
                logger.warning("Database not connected - returning None")
                return None
            cursor = self.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                p.id, 
                p.name, 
                p.description, 
                p.stock, 
                p.category,
                p.created_at,
                p.status,
                s.id as shop_id,
                s.name as shop_name,
                s.verified as shop_verified,
                GROUP_CONCAT(
                    JSON_OBJECT('url', pi.url, 'isPrimary', pi.is_primary) 
                    SEPARATOR ','
                ) as images
            FROM products p
            LEFT JOIN shops s ON p.shop_id = s.id
            LEFT JOIN product_images pi ON p.id = pi.product_id
            WHERE p.id = %s
            GROUP BY p.id
            """
            
            cursor.execute(query, (product_id,))
            result = cursor.fetchone()
            cursor.close()
            
            return result
        except Error as e:
            logger.error(f"Error fetching product {product_id}: {str(e)}")
            return None
    
    def search_products(self, search_query, category=None, limit=10):
        """
        Search products by keyword with real-time stock
        
        Args:
            search_query (str): Search keywords
            category (str): Optional category filter
            limit (int): Max results
        
        Returns:
            list: Matching products
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                p.id, 
                p.name, 
                p.description, 
                p.price,
                p.stock, 
                p.category,
                s.id as shop_id,
                s.name as shop_name,
                s.verified as shop_verified
            FROM products p
            LEFT JOIN shops s ON p.shop_id = s.id
            WHERE (p.name LIKE %s OR p.description LIKE %s)
            AND p.status = 'ACTIVE'
            AND p.stock > 0
            """
            
            params = [f"%{search_query}%", f"%{search_query}%"]
            
            if category:
                query += " AND p.category = %s"
                params.append(category)
            
            query += f" LIMIT {limit}"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()
            
            return results
        except Error as e:
            logger.error(f"Error searching products: {str(e)}")
            return []
    
    def get_product_stock(self, product_id):
        """
        Get real-time product stock level
        
        Args:
            product_id (int): Product ID
        
        Returns:
            dict: Stock info or None
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                id, 
                name, 
                stock, 
                CASE 
                    WHEN stock = 0 THEN 'OUT_OF_STOCK'
                    WHEN stock < 5 THEN 'LOW_STOCK'
                    ELSE 'IN_STOCK'
                END as stock_status
            FROM products
            WHERE id = %s
            """
            
            cursor.execute(query, (product_id,))
            result = cursor.fetchone()
            cursor.close()
            
            return result
        except Error as e:
            logger.error(f"Error fetching stock for product {product_id}: {str(e)}")
            return None
    
    def get_order_details(self, order_id):
        """
        Get order details including status and tracking
        
        Args:
            order_id (int): Order ID
        
        Returns:
            dict: Order details or None
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                o.id,
                o.user_id,
                o.total_price,
                o.status,
                o.tracking_number,
                o.created_at,
                o.updated_at,
                o.estimated_delivery_date,
                s.name as seller_name,
                s.id as seller_id,
                COUNT(oi.id) as item_count
            FROM orders o
            LEFT JOIN shops s ON o.shop_id = s.id
            LEFT JOIN order_items oi ON o.id = oi.order_id
            WHERE o.id = %s
            GROUP BY o.id
            """
            
            cursor.execute(query, (order_id,))
            result = cursor.fetchone()
            cursor.close()
            
            return result
        except Error as e:
            logger.error(f"Error fetching order {order_id}: {str(e)}")
            return None
    
    def get_seller_info(self, seller_id):
        """
        Get seller profile with rating and reviews
        
        Args:
            seller_id (int): Seller/Shop ID
        
        Returns:
            dict: Seller info or None
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                s.id,
                s.name,
                s.description,
                s.verified,
                s.created_at,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(r.id) as review_count,
                COUNT(o.id) as order_count,
                s.response_time_hours
            FROM shops s
            LEFT JOIN reviews r ON s.id = r.shop_id
            LEFT JOIN orders o ON s.id = o.shop_id
            WHERE s.id = %s
            GROUP BY s.id
            """
            
            cursor.execute(query, (seller_id,))
            result = cursor.fetchone()
            cursor.close()
            
            return result
        except Error as e:
            logger.error(f"Error fetching seller {seller_id}: {str(e)}")
            return None
    
    def get_popular_products(self, limit=10):
        """
        Get trending/most popular products based on sales
        
        Args:
            limit (int): Max results
        
        Returns:
            list: Popular products
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = f"""
            SELECT 
                p.id, 
                p.name, 
                p.description, 
                p.price,
                p.stock,
                s.name as shop_name,
                COUNT(oi.id) as sales_count,
                ROUND(AVG(r.rating), 2) as avg_rating
            FROM products p
            LEFT JOIN shops s ON p.shop_id = s.id
            LEFT JOIN order_items oi ON p.id = oi.product_id
            LEFT JOIN reviews r ON p.id = r.product_id
            WHERE p.status = 'ACTIVE'
            AND p.stock > 0
            GROUP BY p.id
            ORDER BY COUNT(oi.id) DESC
            LIMIT {limit}
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            
            return results
        except Error as e:
            logger.error(f"Error fetching popular products: {str(e)}")
            return []
    
    def get_recommended_sellers(self, limit=5):
        """
        Get top-rated, verified sellers
        
        Args:
            limit (int): Max results
        
        Returns:
            list: Recommended sellers
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = f"""
            SELECT 
                s.id,
                s.name,
                s.verified,
                s.description,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(r.id) as review_count,
                COUNT(p.id) as product_count
            FROM shops s
            LEFT JOIN reviews r ON s.id = r.shop_id
            LEFT JOIN products p ON s.id = p.shop_id
            WHERE s.verified = 1
            GROUP BY s.id
            HAVING AVG(r.rating) >= 4
            ORDER BY AVG(r.rating) DESC, COUNT(r.id) DESC
            LIMIT {limit}
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            
            return results
        except Error as e:
            logger.error(f"Error fetching recommended sellers: {str(e)}")
            return []
    
    def get_product_by_category(self, category, limit=10):
        """
        Get products filtered by category with stock info
        
        Args:
            category (str): Product category
            limit (int): Max results
        
        Returns:
            list: Products in category
        """
        try:
            self.reconnect()
            cursor = self.connection.cursor(dictionary=True)
            
            query = f"""
            SELECT 
                p.id, 
                p.name, 
                p.description, 
                p.price,
                p.stock,
                p.category,
                s.name as shop_name,
                s.verified as shop_verified
            FROM products p
            LEFT JOIN shops s ON p.shop_id = s.id
            WHERE p.category = %s
            AND p.status = 'ACTIVE'
            AND p.stock > 0
            ORDER BY p.created_at DESC
            LIMIT {limit}
            """
            
            cursor.execute(query, (category,))
            results = cursor.fetchall()
            cursor.close()
            
            return results
        except Error as e:
            logger.error(f"Error fetching products by category: {str(e)}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Database connection closed")


# Create singleton instance
_db_service = None

def get_database_service():
    """Get or create database service singleton"""
    global _db_service
    if _db_service is None:
        _db_service = DatabaseService()
    return _db_service
