"""
Escalation Service for BizShoppy Chatbot
Determines when to escalate to human agents
"""

import re
from datetime import datetime

class EscalationService:
    """Service to manage escalations to human agents"""
    
    # Complex intents that require escalation (only critical issues)
    COMPLEX_KEYWORDS = [
        'rembourser', 'remboursement', 'refund',
        'plainte', 'complaint', 'frauder', 'fraude', 'fraud',
        'arnaque', 'escroquerie', 'scam', 'stolen', 'volé',
        'juridique', 'legal', 'lawyer', 'avocat',
        'douane', 'customs', 'douanes'
    ]
    
    # Frustration indicators (strong signals only)
    FRUSTRATION_INDICATORS = [
        r'!!!+',  # Multiple exclamation marks
        r'\?\?\?+',  # Multiple question marks
        r'putain|merde|connerie|débile|nul|inutile|horrible|pourri',  # Strong curse words
        r'[A-Z]{5,}',  # 5+ caps (strong shouting)
        r'jamais.*marche|impossible|arnaque|escroquerie|faux|mensonge',  # Strong negatives/accusations
        r'vol|stolen|hack'  # Security concerns
    ]
    
    @staticmethod
    def should_escalate(message, intent, previous_escalations=0):
        """
        Determine if conversation should be escalated to human
        
        Args:
            message (str): User message
            intent (str): Detected intent
            previous_escalations (int): Number of previous escalation requests
        
        Returns:
            bool: True if should escalate
        """
        # Check for explicit escalation requests (more strict)
        if EscalationService._is_escalation_request(message):
            return True
        
        # Check for strong frustration indicators (raised threshold)
        if EscalationService._detect_frustration(message) > 2:
            return True
        
        # Check for very complex issues (more strict)
        if EscalationService._is_complex_issue(message) and EscalationService._detect_frustration(message) > 1:
            return True
        
        # If multiple escalation attempts, escalate
        if previous_escalations >= 3:
            return True
        
        return False
    
    @staticmethod
    def _is_escalation_request(message):
        """
        Check if user explicitly requests human agent
        
        Args:
            message (str): User message
        
        Returns:
            bool: True if escalation requested
        """
        text_lower = message.lower()
        
        # Strong escalation patterns (user explicitly wants to talk to someone)
        strong_patterns = [
            r'veux.*parler.*agent|je veux parler|parler.*personne|speak.*agent|talk.*human',
            r'agent.*humain|agent.*support|support.*agent|service.*client|customer.*service',
            r'besoin.*humain|need.*human|contact.*support|support.*team'
        ]
        
        for pattern in strong_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False
    
    @staticmethod
    def _detect_frustration(message):
        """
        Detect frustration in user message
        
        Args:
            message (str): User message
        
        Returns:
            int: Count of frustration indicators found
        """
        text_lower = message.lower()
        count = 0
        
        for pattern in EscalationService.FRUSTRATION_INDICATORS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                count += 1
        
        # Return count instead of boolean for more granular control
        return count
    
    @staticmethod
    def _is_complex_issue(message):
        """
        Check if issue is too complex for bot
        
        Args:
            message (str): User message
        
        Returns:
            bool: True if complex issue
        """
        text_lower = message.lower()
        
        for keyword in EscalationService.COMPLEX_KEYWORDS:
            if keyword in text_lower:
                return True
        
        return False
    
    @staticmethod
    def get_escalation_message():
        """
        Get escalation message for customer
        
        Returns:
            str: Escalation message in French
        """
        return """Je comprends que votre demande nécessite une attention particulière. 

Je vais vous connecter avec un agent support qui pourra mieux vous aider. 
Un agent vous répondra dans les prochaines minutes.

Merci de votre patience! 🤝"""
    
    @staticmethod
    def get_escalation_response(original_message, session_id, user_id=None):
        """
        Get escalation response to send to user
        
        Args:
            original_message (str): Original user message
            session_id (str): Session ID
            user_id (str): User ID if logged in
        
        Returns:
            dict: Escalation response
        """
        return {
            "response": EscalationService.get_escalation_message(),
            "intent": "escalation",
            "data": {
                "search_query": None,
                "order_id": None,
                "escalation": True,
                "escalation_reason": "complex_issue",
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id,
                "user_id": user_id,
                "original_message": original_message
            }
        }
