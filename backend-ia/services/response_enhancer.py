"""
Response Enhancer Service for BizShoppy Chatbot
Improves and enhances chatbot responses for better quality
"""

class ResponseEnhancer:
    """Service to enhance and improve chatbot responses"""
    
    @staticmethod
    def enhance_faq_response(response, message):
        """
        Enhance FAQ responses with relevant information
        
        Args:
            response (str): Original response
            message (str): User message
        
        Returns:
            str: Enhanced response
        """
        message_lower = message.lower()
        
        # Add specific info based on keywords
        if any(word in message_lower for word in ['livraison', 'delivery', 'shipping', 'délai']):
            if 'gratuit' not in response.lower() and 'free' not in response.lower():
                response += " 📦 Livraison gratuite à partir de 50€."
        
        if any(word in message_lower for word in ['retour', 'return', 'échange', 'exchange']):
            if '30' not in response and 'jours' not in response.lower():
                response += " Vous avez 30 jours pour retourner votre produit."
        
        if any(word in message_lower for word in ['paiement', 'payment', 'clicktopay']):
            if 'clicktopay' not in response.lower():
                response += " 🛡️ ClickToPay est sécurisé et instantané."
        
        return response
    
    @staticmethod
    def enhance_product_search_response(response, keywords):
        """
        Enhance product search responses
        
        Args:
            response (str): Original response
            keywords (str): Extracted search keywords
        
        Returns:
            str: Enhanced response
        """
        if keywords:
            # Ensure the response mentions what we're searching for
            if keywords.lower() not in response.lower():
                response = response.replace("Je vais chercher", f"Je vais chercher des {keywords}").replace("vous cherchez", f"vous cherchez des {keywords}")
        
        # Add encouragement if empty
        if 'je vais' not in response.lower() and 'searching' not in response.lower():
            response += " Laissez-moi trouver les meilleures options pour vous. 🔍"
        
        return response
    
    @staticmethod
    def enhance_order_tracking_response(response, order_id):
        """
        Enhance order tracking responses
        
        Args:
            response (str): Original response
            order_id (str): Extracted order ID
        
        Returns:
            str: Enhanced response
        """
        if order_id:
            # Ensure we mention the order number
            if f"#{order_id}" not in response and order_id not in response:
                response = response.replace("votre commande", f"votre commande #{order_id}")
        
        # Add tracking emoji if appropriate
        if 'livraison' in response.lower() or 'delivery' in response.lower():
            if '🚚' not in response:
                response += " 🚚"
        
        return response
    
    @staticmethod
    def improve_response_quality(response_dict, original_message, intent):
        """
        Improve overall response quality
        
        Args:
            response_dict (dict): Response object
            original_message (str): Original user message
            intent (str): Detected intent
        
        Returns:
            dict: Improved response dict
        """
        response_text = response_dict.get('response', '')
        
        # Enhance based on intent
        if intent == 'faq':
            response_text = ResponseEnhancer.enhance_faq_response(
                response_text, 
                original_message
            )
        elif intent == 'product_search':
            keywords = response_dict.get('data', {}).get('search_query')
            response_text = ResponseEnhancer.enhance_product_search_response(
                response_text, 
                keywords
            )
        elif intent == 'order_tracking':
            order_id = response_dict.get('data', {}).get('order_id')
            response_text = ResponseEnhancer.enhance_order_tracking_response(
                response_text, 
                order_id
            )
        
        # Ensure conciseness (max 3-4 sentences unless necessary)
        sentences = [s.strip() for s in response_text.split('.') if s.strip()]
        if len(sentences) > 4 and intent != 'escalation':
            # Keep only essential sentences
            response_text = '. '.join(sentences[:3]) + ('.' if sentences else '')
        
        # Ensure it ends with proper punctuation
        response_text = response_text.rstrip()
        if response_text and not response_text[-1] in '.!?':
            response_text += '.'
        
        response_dict['response'] = response_text
        return response_dict
