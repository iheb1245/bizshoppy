"""
Feedback Service for BizShoppy AI Chatbot
Manages user feedback (👍 / 👎) on chatbot responses
Stores feedback in database for continuous improvement
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class FeedbackService:
    """Service to handle chatbot feedback collection and analysis"""
    
    @staticmethod
    def save_feedback(user_id, session_id, message, chatbot_response, intent, feedback_rating, feedback_comment=None):
        """
        Save user feedback for a chatbot response
        
        Args:
            user_id (str): User ID
            session_id (str): Chat session ID
            message (str): Original user message
            chatbot_response (str): Chatbot's response
            intent (str): Detected intent
            feedback_rating (bool): True for 👍 (positive), False for 👎 (negative)
            feedback_comment (str): Optional user comment on feedback
        
        Returns:
            bool: Success status
        """
        try:
            # Import here to avoid circular dependency
            from services.database_service import get_database_service
            db_service = get_database_service()
            cursor = db_service.connection.cursor()
            
            query = """
            INSERT INTO chatbot_feedback 
            (user_id, session_id, user_message, chatbot_response, intent, rating, comment, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.execute(query, (
                user_id,
                session_id,
                message[:500],  # Truncate long messages
                chatbot_response[:1000],  # Truncate long responses
                intent,
                1 if feedback_rating else 0,  # 1 for positive, 0 for negative
                feedback_comment[:500] if feedback_comment else None,
                datetime.now().isoformat()
            ))
            
            db_service.connection.commit()
            cursor.close()
            
            logger.info(f"✅ Feedback saved for session {session_id}")
            return True
            
        except Error as e:
            logger.error(f"❌ Error saving feedback: {str(e)}")
            return False
    
    @staticmethod
    def get_feedback_stats():
        """
        Get overall chatbot feedback statistics
        
        Returns:
            dict: Feedback stats (positive %, total, etc)
        """
        try:
            from services.database_service import get_database_service
            db_service = get_database_service()
            cursor = db_service.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                COUNT(*) as total_feedback,
                SUM(rating) as positive_count,
                COUNT(*) - SUM(rating) as negative_count,
                ROUND(SUM(rating) * 100 / COUNT(*), 2) as positive_percentage,
                ROUND((COUNT(*) - SUM(rating)) * 100 / COUNT(*), 2) as negative_percentage
            FROM chatbot_feedback
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            """
            
            cursor.execute(query)
            result = cursor.fetchone()
            cursor.close()
            
            return result or {}
            
        except Error as e:
            logger.error(f"Error fetching feedback stats: {str(e)}")
            return {}
    
    @staticmethod
    def get_feedback_by_intent():
        """
        Get feedback breakdown by intent type
        
        Returns:
            list: Feedback stats per intent
        """
        try:
            from services.database_service import get_database_service
            db_service = get_database_service()
            cursor = db_service.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                intent,
                COUNT(*) as total,
                SUM(rating) as positive,
                COUNT(*) - SUM(rating) as negative,
                ROUND(SUM(rating) * 100 / COUNT(*), 2) as satisfaction_rate
            FROM chatbot_feedback
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY intent
            ORDER BY total DESC
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            logger.error(f"Error fetching feedback by intent: {str(e)}")
            return []
    
    @staticmethod
    def get_low_quality_responses():
        """
        Get chatbot responses with low satisfaction
        These need improvement
        
        Returns:
            list: Low-quality response patterns
        """
        try:
            from services.database_service import get_database_service
            db_service = get_database_service()
            cursor = db_service.connection.cursor(dictionary=True)
            
            query = """
            SELECT 
                intent,
                chatbot_response,
                COUNT(*) as negative_feedback_count,
                GROUP_CONCAT(DISTINCT comment SEPARATOR ' | ') as feedback_comments
            FROM chatbot_feedback
            WHERE rating = 0
            AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY intent, chatbot_response
            ORDER BY negative_feedback_count DESC
            LIMIT 10
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            logger.error(f"Error fetching low-quality responses: {str(e)}")
            return []
    
    @staticmethod
    def get_user_feedback_history(user_id, limit=20):
        """
        Get feedback history for a specific user
        
        Args:
            user_id (str): User ID
            limit (int): Max results
        
        Returns:
            list: User's feedback history
        """
        try:
            from services.database_service import get_database_service
            db_service = get_database_service()
            cursor = db_service.connection.cursor(dictionary=True)
            
            query = f"""
            SELECT 
                user_message,
                chatbot_response,
                intent,
                rating,
                comment,
                created_at
            FROM chatbot_feedback
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT {limit}
            """
            
            cursor.execute(query, (user_id,))
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            logger.error(f"Error fetching user feedback history: {str(e)}")
            return []


# Helper function to create feedback table if it doesn't exist
def create_feedback_table():
    """Create chatbot_feedback table if it doesn't exist"""
    try:
        from services.database_service import get_database_service
        db_service = get_database_service()
        cursor = db_service.connection.cursor()
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS chatbot_feedback (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(255),
            session_id VARCHAR(255),
            user_message TEXT,
            chatbot_response TEXT,
            intent VARCHAR(50),
            rating INT(1),
            comment TEXT,
            created_at DATETIME,
            INDEX idx_user_id (user_id),
            INDEX idx_session_id (session_id),
            INDEX idx_intent (intent),
            INDEX idx_rating (rating),
            INDEX idx_created_at (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        
        cursor.execute(create_table_query)
        db_service.connection.commit()
        cursor.close()
        
        logger.info("✅ chatbot_feedback table ready")
        
    except Error as e:
        logger.error(f"Error creating feedback table: {str(e)}")
