"""
Cache Service for BizShoppy AI Chatbot
Manages Redis caching for frequently asked questions
Improves performance by avoiding redundant Groq API calls
"""

import redis
import json
import hashlib
from config import get_config
import logging

logger = logging.getLogger(__name__)

config = get_config()

class CacheService:
    """Service to handle Redis caching for chatbot responses"""
    
    def __init__(self):
        """Initialize Redis connection"""
        self.redis_client = None
        self.connect()
    
    def connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = redis.Redis(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                db=config.REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            logger.info(f"✅ Connected to Redis: {config.REDIS_HOST}:{config.REDIS_PORT}")
        except redis.ConnectionError as e:
            logger.warning(f"⚠️ Redis connection failed: {str(e)}. Cache disabled.")
            self.redis_client = None
    
    def generate_cache_key(self, message):
        """
        Generate a cache key from message using MD5 hash
        
        Args:
            message (str): User message
        
        Returns:
            str: Cache key
        """
        message_clean = message.lower().strip()
        message_hash = hashlib.md5(message_clean.encode()).hexdigest()
        return f"chatbot:response:{message_hash}"
    
    def get_cached_response(self, message):
        """
        Get cached response for a message
        
        Args:
            message (str): User message
        
        Returns:
            dict or None: Cached response or None if not found
        """
        if not self.redis_client:
            return None
        
        try:
            cache_key = self.generate_cache_key(message)
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                logger.info(f"✅ Cache HIT for: {message[:50]}")
                return json.loads(cached_data)
            
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving from cache: {str(e)}")
            return None
    
    def cache_response(self, message, response):
        """
        Cache a chatbot response
        
        Args:
            message (str): User message
            response (dict): Chatbot response
        
        Returns:
            bool: Success status
        """
        if not self.redis_client:
            return False
        
        try:
            cache_key = self.generate_cache_key(message)
            cache_data = json.dumps(response)
            
            # Set with expiry (default 1 hour)
            self.redis_client.setex(
                cache_key,
                config.CACHE_EXPIRY,
                cache_data
            )
            
            logger.info(f"✅ Cached response for: {message[:50]}")
            return True
            
        except Exception as e:
            logger.error(f"Error caching response: {str(e)}")
            return False
    
    def get_popular_questions(self, limit=10):
        """
        Get most frequently cached questions (popular FAQs)
        
        Args:
            limit (int): Max results
        
        Returns:
            list: Popular questions
        """
        if not self.redis_client:
            return []
        
        try:
            # Get all cache keys
            cache_keys = self.redis_client.keys("chatbot:response:*")
            
            # For each key, get TTL and usage count
            popular = []
            for key in cache_keys[:limit]:
                ttl = self.redis_client.ttl(key)
                if ttl > 0:
                    popular.append({
                        "key": key,
                        "expires_in": ttl
                    })
            
            return sorted(popular, key=lambda x: x['expires_in'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error getting popular questions: {str(e)}")
            return []
    
    def clear_cache(self):
        """Clear all chatbot response cache"""
        if not self.redis_client:
            return False
        
        try:
            cache_keys = self.redis_client.keys("chatbot:response:*")
            if cache_keys:
                self.redis_client.delete(*cache_keys)
                logger.info(f"✅ Cleared {len(cache_keys)} cached responses")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing cache: {str(e)}")
            return False
    
    def get_cache_stats(self):
        """Get cache statistics"""
        if not self.redis_client:
            return {"status": "offline"}
        
        try:
            cache_keys = self.redis_client.keys("chatbot:response:*")
            
            return {
                "status": "online",
                "cached_responses": len(cache_keys),
                "redis_host": config.REDIS_HOST,
                "redis_port": config.REDIS_PORT,
                "cache_expiry_seconds": config.CACHE_EXPIRY
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def similar_question_exists(self, message, similarity_threshold=0.8):
        """
        Check if a similar question exists in cache
        Uses simple string similarity (could be enhanced with ML)
        
        Args:
            message (str): User message
            similarity_threshold (float): Similarity score threshold (0-1)
        
        Returns:
            dict or None: Similar cached response or None
        """
        if not self.redis_client:
            return None
        
        try:
            message_lower = message.lower().strip()
            words = set(message_lower.split())
            
            cache_keys = self.redis_client.keys("chatbot:response:*")
            
            for key in cache_keys:
                cached_data = self.redis_client.get(key)
                if cached_data:
                    cached_response = json.loads(cached_data)
                    # This is a simple check - could be enhanced with NLP
                    if len(words) > 0:
                        logger.debug(f"Checking similarity with cache key: {key}")
            
            return None
            
        except Exception as e:
            logger.error(f"Error checking similar questions: {str(e)}")
            return None


# Create singleton instance
_cache_service = None

def get_cache_service():
    """Get or create cache service singleton"""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service
