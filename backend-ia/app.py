"""
BizShoppy AI Chatbot Backend
Flask application for handling AI-powered customer support
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from config import get_config
from routes.chatbot import chatbot_bp
from datetime import datetime
import logging

# Initialize Flask app
app = Flask(__name__)

# Load configuration
config = get_config()

# Configure Flask
app.config['JSON_SORT_KEYS'] = False
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True

# Setup CORS - Simple configuration that accepts all origins in development
CORS(app)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Register blueprints
app.register_blueprint(chatbot_bp)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "BizShoppy AI Chatbot Backend",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "environment": config.ENV
    }), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        "message": "Welcome to BizShoppy AI Chatbot API",
        "service": "BizShoppy AI Chatbot Backend",
        "version": "1.0.0",
        "endpoints": {
            "GET /health": "Health check",
            "GET /api/chatbot/health": "Chatbot health check",
            "POST /api/chatbot/message": "Send message to chatbot",
            "GET /api/chatbot/session/<session_id>": "Get session history",
            "DELETE /api/chatbot/session/<session_id>": "Delete session"
        },
        "documentation": "See README.md for full API documentation"
    }), 200

@app.errorhandler(400)
def bad_request(error):
    """Handle 400 errors"""
    return jsonify({
        "error": "Bad Request",
        "message": str(error.description),
        "status": 400
    }), 400

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": "Not Found",
        "message": "The requested resource was not found",
        "status": 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        "error": "Internal Server Error",
        "message": "An error occurred on the server",
        "status": 500
    }), 500

@app.before_request
def before_request():
    """Log incoming requests"""
    logger.info(f"{request.method} {request.path}")

@app.after_request
def after_request(response):
    """Add security headers"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

if __name__ == '__main__':
    # Log startup info
    logger.info(f"Starting BizShoppy AI Chatbot Backend")
    logger.info(f"Environment: {config.ENV}")
    logger.info(f"Debug mode: {config.DEBUG}")
    logger.info(f"CORS enabled for: {config.FRONTEND_URL}")
    logger.info(f"Groq Model: {config.GROQ_MODEL}")
    
    # Run the app
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
