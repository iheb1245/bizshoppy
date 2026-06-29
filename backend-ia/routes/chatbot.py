"""
Chatbot Routes for BizShoppy AI Backend
Handles all chatbot API endpoints
"""

from flask import Blueprint, request, jsonify
from services.groq_service import GroqService
from services.intent_service import IntentService
from services.escalation_service import EscalationService
from services.response_enhancer import ResponseEnhancer
from services.database_service import get_database_service, DatabaseService
from services.feedback_service import FeedbackService
from services.cache_service import get_cache_service
import uuid
from datetime import datetime
import traceback
import logging

# Set up logging
logger = logging.getLogger(__name__)
chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')

# Initialize services
groq_service = GroqService()

# Session storage (in production, use Redis or database)
conversation_sessions = {}

@chatbot_bp.route('/message', methods=['POST'])
def send_message():
    """
    POST /api/chatbot/message
    Handle user message and return chatbot response
    """
    try:
        # Get request data
        data = request.get_json()
        
        # Validate required fields
        if not data or 'message' not in data:
            return jsonify({
                "error": "Missing required field: message",
                "response": "Veuillez envoyer un message",
                "intent": "general",
                "data": {
                    "search_query": None,
                    "order_id": None,
                    "escalation": False
                }
            }), 400
        
        # Extract fields
        message = data.get('message', '').strip()
        session_id = data.get('session_id') or str(uuid.uuid4())
        user_id = data.get('user_id')
        conversation_history = data.get('conversation_history', [])
        
        # Validate message
        if not message or len(message) < 1:
            return jsonify({
                "error": "Message cannot be empty",
                "response": "Veuillez écrire un message",
                "intent": "general",
                "data": {
                    "search_query": None,
                    "order_id": None,
                    "escalation": False
                }
            }), 400
        
        if len(message) > 2000:
            return jsonify({
                "error": "Message too long",
                "response": "Votre message est trop long (max 2000 caractères)",
                "intent": "general",
                "data": {
                    "search_query": None,
                    "order_id": None,
                    "escalation": False
                }
            }), 400
        
        # Check for escalation first
        previous_escalations = len([m for m in conversation_history if isinstance(m, dict) and m.get('intent') == 'escalation'])
        
        if EscalationService.should_escalate(message, 'general', previous_escalations):
            response = EscalationService.get_escalation_response(message, session_id, user_id)
            return jsonify({
                **response,
                "session_id": session_id
            }), 200
        
        # Try to get from cache first
        cache_service = get_cache_service()
        cached_response = cache_service.get_cached_response(message)
        if cached_response:
            return jsonify({
                **cached_response,
                "session_id": session_id,
                "cached": True
            }), 200
        
        # Get response from Groq
        response = groq_service.get_response(message, conversation_history)
        
        # Refine response with additional analysis
        response = IntentService.refine_response(response, message)
        
        intent = response.get('intent', 'general')
        
        # Try to enrich response with database data (but don't fail if DB is down)
        try:
            db_service = get_database_service()
            
            # Enrich response based on intent
            if intent == 'product_search' and response['data'].get('search_query'):
                search_query = response['data']['search_query']
                products = db_service.search_products(search_query, limit=5)
                if products:
                    # Add product context to response
                    response['data']['products_found'] = len(products)
                    response['_internal_products'] = products  # For logging/enrichment
            
            elif intent == 'order_tracking' and response['data'].get('order_id'):
                order_id = response['data']['order_id']
                order_details = db_service.get_order_details(order_id)
                if order_details:
                    response['_internal_order'] = order_details  # For enrichment
            
            elif intent == 'recommendation':
                popular = db_service.get_popular_products(limit=5)
                if popular:
                    response['_internal_popular'] = popular
            
            elif intent == 'price_comparison':
                # Get top sellers for comparison context
                sellers = db_service.get_recommended_sellers(limit=3)
                if sellers:
                    response['_internal_sellers'] = sellers
        except Exception as db_error:
            print(f"Database enrichment error (non-critical): {str(db_error)}")
            # Continue without database enrichment
        
        # Enhance response quality
        try:
            response = ResponseEnhancer.improve_response_quality(
                response, 
                message,
                intent
            )
        except Exception as enhance_error:
            print(f"Response enhancement error: {str(enhance_error)}")
            # Continue with non-enhanced response
        
        # Cache the response for future similar queries (optional)
        try:
            cache_service.cache_response(message, response)
        except Exception as cache_error:
            print(f"Cache error (non-critical): {str(cache_error)}")
            # Continue without caching
        
        # Add session ID to response
        response['session_id'] = session_id
        response['timestamp'] = datetime.now().isoformat()
        
        # Store in session (for context)
        if session_id not in conversation_sessions:
            conversation_sessions[session_id] = {
                'user_id': user_id,
                'created_at': datetime.now().isoformat(),
                'messages': []
            }
        
        # Add message to session
        conversation_sessions[session_id]['messages'].append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Add response to session
        conversation_sessions[session_id]['messages'].append({
            'role': 'assistant',
            'content': response.get('response'),
            'intent': response.get('intent'),
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify(response), 200
    
    except Exception as e:
        error_msg = str(e)
        error_traceback = traceback.format_exc()
        logger.error(f"❌ Error in /message endpoint: {error_msg}")
        logger.error(f"Traceback: {error_traceback}")
        print(f"❌ ERROR: {error_msg}")
        print(f"TRACEBACK:\n{error_traceback}")
        
        return jsonify({
            "error": error_msg,
            "response": "Une erreur s'est produite. Vérifiez les logs du serveur Flask.",
            "intent": "general",
            "data": {
                "search_query": None,
                "order_id": None,
                "escalation": True
            }
        }), 500

@chatbot_bp.route('/health', methods=['GET'])
def health_check():
    """
    GET /api/chatbot/health
    Check if API is running
    """
    try:
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "service": "BizShoppy AI Chatbot",
            "version": "1.0.0"
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@chatbot_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    """
    POST /api/chatbot/feedback
    Save user feedback (👍 / 👎) on chatbot response
    """
    try:
        # Get request data
        data = request.get_json()
        
        # Validate required fields
        if not data or 'session_id' not in data or 'rating' not in data:
            return jsonify({
                "error": "Missing required fields: session_id, rating",
                "success": False
            }), 400
        
        # Extract fields
        session_id = data.get('session_id')
        user_id = data.get('user_id')
        rating = data.get('rating')  # True for positive (👍), False for negative (👎)
        comment = data.get('comment', '')
        message_text = data.get('message', '')
        response_text = data.get('response', '')
        intent = data.get('intent', 'general')
        
        # Get session data for context if not provided
        if session_id in conversation_sessions and not message_text:
            session = conversation_sessions[session_id]
            if len(session.get('messages', [])) >= 2:
                message_text = session['messages'][-2].get('content', '')
                response_text = session['messages'][-1].get('content', '')
        
        # Save feedback
        success = FeedbackService.save_feedback(
            user_id=user_id or session_id,
            session_id=session_id,
            message=message_text,
            chatbot_response=response_text,
            intent=intent,
            feedback_rating=rating,
            feedback_comment=comment
        )
        
        if success:
            return jsonify({
                "success": True,
                "message": "Merci pour votre feedback! 👍",
                "session_id": session_id,
                "feedback_recorded": True
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Failed to save feedback",
                "session_id": session_id
            }), 500
    
    except Exception as e:
        print(f"Error in /feedback endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@chatbot_bp.route('/stats', methods=['GET'])
def get_stats():
    """
    GET /api/chatbot/stats
    Get chatbot performance statistics
    """
    try:
        # Get feedback stats
        overall_stats = FeedbackService.get_feedback_stats()
        intent_stats = FeedbackService.get_feedback_by_intent()
        low_quality = FeedbackService.get_low_quality_responses()
        
        # Get cache stats
        cache_service = get_cache_service()
        cache_stats = cache_service.get_cache_stats()
        
        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "feedback": {
                "overall": overall_stats,
                "by_intent": intent_stats,
                "low_quality_responses": low_quality
            },
            "cache": cache_stats,
            "sessions_active": len(conversation_sessions)
        }), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

@chatbot_bp.route('/session/<session_id>', methods=['GET'])
def get_session(session_id):
    """
    GET /api/chatbot/session/<session_id>
    Get conversation session history
    """
    try:
        if session_id not in conversation_sessions:
            return jsonify({
                "error": "Session not found",
                "session_id": session_id
            }), 404
        
        session = conversation_sessions[session_id]
        return jsonify({
            "session_id": session_id,
            "user_id": session.get('user_id'),
            "created_at": session.get('created_at'),
            "messages": session.get('messages', []),
            "message_count": len(session.get('messages', []))
        }), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

@chatbot_bp.route('/session/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """
    DELETE /api/chatbot/session/<session_id>
    Delete a conversation session
    """
    try:
        if session_id not in conversation_sessions:
            return jsonify({
                "error": "Session not found",
                "session_id": session_id
            }), 404
        
        del conversation_sessions[session_id]
        return jsonify({
            "success": True,
            "message": "Session deleted",
            "session_id": session_id
        }), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500
