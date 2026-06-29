"""
Intent Detection Service for BizShoppy Chatbot
Helps identify and refine detected intents from Groq responses
"""

import re
import json

class IntentService:
    """Service to handle intent detection and refinement"""
    
    # Keywords for each intent
    FAQ_KEYWORDS = [
        'politique', 'retour', 'livraison', 'paiement', 'contact', 'compte', 'sécurité',
        'clicktopay', 'tarif', 'gratuit', 'frais', 'inscription', 'vendeur', 'product',
        'comment', 'quoi', 'où', 'quand', 'combien', 'pouvez', 'pouvez-vous',
        'what', 'how', 'when', 'where', 'price', 'cost', 'fee', 'register', 'seller'
    ]
    
    PRODUCT_SEARCH_KEYWORDS = [
        'cherche', 'looking for', 'je veux', 'i want', 'je recherche', 'search',
        'trouver', 'find', 'montrez', 'show', 'affiche', 'display', 'besoin',
        'need', 'avez', 'have', 'marque', 'brand', 'modèle', 'model', 'couleur', 'color',
        'taille', 'size', 'prix', 'price', 'budget'
    ]
    
    ORDER_TRACKING_KEYWORDS = [
        'commande', 'order', 'suivi', 'tracking', 'statut', 'status', 'où',
        'where', 'livraison', 'delivery', 'reçu', 'received', 'arrivée', 'arrival',
        'arrived', 'numéro', 'number', 'numéro de commande', 'order number',
        'numéro de suivi', 'tracking number', 'quand', 'when', 'suivre', 'track'
    ]
    
    ESCALATION_KEYWORDS = [
        'agent', 'humain', 'human', 'parler', 'talk', 'support', 'aide',
        'help', 'problème', 'problem', 'issue', 'frustré', 'frustrated', 'angry',
        'énervé', 'inutile', 'useless', 'nul', 'stupid', 'débile', 'imbécile'
    ]
    
    COMPLAINT_KEYWORDS = [
        'réclamation', 'complaint', 'défectueux', 'defective', 'cassé', 'broken',
        'problem', 'problème produit', 'mauvaise qualité', 'bad quality', 'endommagé',
        'damaged', 'non fonctionnel', 'not working', 'chargeur ne fonctionne pas',
        'écran cassé', 'screen broken', 'plainte', 'report', 'réclamer', 'claim',
        'usé', 'worn out', 'déçu', 'disappointed', 'produit dégradé'
    ]
    
    RECOMMENDATION_KEYWORDS = [
        'recommande', 'recommend', 'meilleur produit', 'best product', 'que me conseilles',
        'advice', 'conseil', 'populaire', 'popular', 'tendance', 'trending', 'top vente',
        'best seller', 'bon rapport qualité prix', 'good value', 'moins cher', 'cheaper',
        'le plus vendu', 'bestseller', 'tu conseilles quoi', 'what do you suggest',
        'quel est le meilleur', 'which is best', 'avis', 'opinion'
    ]
    
    PRICE_COMPARISON_KEYWORDS = [
        'moins cher', 'cheaper', 'comparer', 'compare', 'meilleur prix', 'best price',
        'promotion', 'deal', 'réduction', 'discount', 'soldes', 'sale', 'rabais',
        'prix bas', 'low price', 'cher', 'expensive', 'coûte combien', 'how much',
        'comparer les prix', 'price comparison', 'moins dépenser', 'save money',
        'offre spéciale', 'special offer', 'code promo', 'promo code', 'coupon'
    ]
    
    # Order ID patterns
    ORDER_ID_PATTERNS = [
        r'#(\d+)',  # #123456
        r'commande\s+(\d+)',  # commande 123456
        r'order\s+(\d+)',  # order 123456
        r'cmd\s*(\d+)',  # cmd 123456
    ]
    
    @staticmethod
    def extract_order_id(text):
        """
        Extract order ID from user message
        
        Args:
            text (str): User message
        
        Returns:
            str or None: Extracted order ID
        """
        text_lower = text.lower()
        
        for pattern in IntentService.ORDER_ID_PATTERNS:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def extract_search_keywords(text):
        """
        Extract product search keywords from user message
        
        Args:
            text (str): User message
        
        Returns:
            str: Extracted keywords
        """
        # Remove common words
        stop_words = ['je', 'vous', 'la', 'le', 'les', 'un', 'une', 'de', 'du', 'des', 'et', 'ou', 'mais', 'pour', 'par']
        
        # Split text into words
        words = text.lower().split()
        
        # Filter out stop words and short words
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Join keywords
        return ' '.join(keywords[:10])  # Keep first 10 keywords max
    
    @staticmethod
    def detect_frustration(text):
        """
        Detect if user is frustrated or angry
        Advanced detection: French, Tunisian Arabic, and tone analysis
        
        Args:
            text (str): User message
        
        Returns:
            bool: True if user seems frustrated
        """
        text_lower = text.lower()
        
        # Count uppercase letters and exclamation marks
        uppercase_count = sum(1 for c in text if c.isupper())
        exclamation_count = text.count('!')
        question_mark_count = text.count('?')
        
        # Strong frustration indicators (tone-based)
        if uppercase_count > len(text) * 0.3:  # More than 30% uppercase = SHOUTING
            return True
        if exclamation_count >= 3:  # Multiple exclamation marks
            return True
        if question_mark_count >= 3:  # Multiple question marks
            return True
        
        # French frustration keywords
        french_frustration = [
            'putain', 'merde', 'connerie', 'débile', 'nul', 'inutile', 'horrible',
            'déçu', 'arnaque', 'jamais', 'impossible', 'pas bon', 'très mauvais',
            'très mauvaise', 'incompétent', 'misérable', 'pourri', 'naze', 'poubelle',
            'dégueulasse', 'affaire', 'arnaqué', 'trompé', 'volé'
        ]
        
        # Tunisian Arabic (Darija) frustration keywords
        tunisian_frustration = [
            'kharap', 'kharbik', 'mellal', 'mokhtara', 'bahya', 'wahed khifa',
            'nqis', 'taahot', 'sakhra', 'khayib', 'mkhay', 'mtaahhid', 'mta3b',
            'masr', 'skhifa', 'shkel', 'ezzit', 'wahed bela', 'galb', 'raha',
            'mkhaybin', 'ghir', 'walu', 'bezzef khater', 'mlih mlah', 'mta3ah',
            'raqua', 'khbilha', 'khasrat', 'bela ma3na'
        ]
        
        # Check for frustration keywords in French
        for word in french_frustration:
            if word in text_lower:
                return True
        
        # Check for Tunisian Arabic frustration keywords
        for word in tunisian_frustration:
            if word in text_lower:
                return True
        
        # Pattern matching for compound expressions
        frustration_patterns = [
            r'ne marche pas',  # doesn't work
            r'ne fonctionne pas',  # not functioning
            r'complètement',  # completely (when used negatively)
            r'absolument',  # absolutely (when used negatively)
            r'vraiment',  # really (when used negatively)
        ]
        
        for pattern in frustration_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False
    
    @staticmethod
    def validate_json_response(response_dict):
        """
        Validate that response has required fields
        
        Args:
            response_dict (dict): Response from Groq
        
        Returns:
            dict: Validated response with defaults
        """
        required_fields = {
            'response': 'Je suis ici pour vous aider. Comment puis-je vous assister?',
            'intent': 'general',
            'data': {
                'search_query': None,
                'order_id': None,
                'escalation': False
            }
        }
        
        # Ensure all required fields exist
        if not isinstance(response_dict, dict):
            return required_fields
        
        # Ensure response field exists
        if 'response' not in response_dict or not isinstance(response_dict['response'], str):
            response_dict['response'] = required_fields['response']
        
        # Ensure intent field exists
        if 'intent' not in response_dict:
            response_dict['intent'] = 'general'
        else:
            valid_intents = ['faq', 'product_search', 'order_tracking', 'escalation', 'complaint', 'recommendation', 'price_comparison', 'general']
            if response_dict['intent'] not in valid_intents:
                response_dict['intent'] = 'general'
        
        # Ensure data field exists with all subfields
        if 'data' not in response_dict or not isinstance(response_dict['data'], dict):
            response_dict['data'] = required_fields['data']
        else:
            if 'search_query' not in response_dict['data']:
                response_dict['data']['search_query'] = None
            if 'order_id' not in response_dict['data']:
                response_dict['data']['order_id'] = None
            if 'escalation' not in response_dict['data']:
                response_dict['data']['escalation'] = False
        
        return response_dict
    
    @staticmethod
    def refine_response(response_dict, original_message):
        """
        Refine response based on additional analysis
        
        Args:
            response_dict (dict): Response from Groq
            original_message (str): Original user message
        
        Returns:
            dict: Refined response
        """
        # Validate response structure
        response_dict = IntentService.validate_json_response(response_dict)
        
        # Check for frustration
        if IntentService.detect_frustration(original_message):
            response_dict['data']['escalation'] = True
        
        # Try to extract order ID for order_tracking intent
        if response_dict['intent'] == 'order_tracking' and not response_dict['data']['order_id']:
            order_id = IntentService.extract_order_id(original_message)
            if order_id:
                response_dict['data']['order_id'] = order_id
        
        # Try to extract search keywords for product_search intent
        if response_dict['intent'] == 'product_search' and not response_dict['data']['search_query']:
            keywords = IntentService.extract_search_keywords(original_message)
            if keywords:
                response_dict['data']['search_query'] = keywords
        
        return response_dict
    
    @staticmethod
    def detect_intent(text):
        """
        Detect the primary intent from user message
        
        Args:
            text (str): User message
        
        Returns:
            str: Detected intent ('complaint', 'recommendation', 'price_comparison', etc)
        """
        text_lower = text.lower()
        
        # Count keyword matches for each intent
        intent_scores = {
            'complaint': 0,
            'recommendation': 0,
            'price_comparison': 0,
            'order_tracking': 0,
            'product_search': 0,
            'faq': 0
        }
        
        # Score complaint keywords
        for keyword in IntentService.COMPLAINT_KEYWORDS:
            if keyword in text_lower:
                intent_scores['complaint'] += 1
        
        # Score recommendation keywords
        for keyword in IntentService.RECOMMENDATION_KEYWORDS:
            if keyword in text_lower:
                intent_scores['recommendation'] += 1
        
        # Score price_comparison keywords
        for keyword in IntentService.PRICE_COMPARISON_KEYWORDS:
            if keyword in text_lower:
                intent_scores['price_comparison'] += 1
        
        # Score order tracking keywords
        for keyword in IntentService.ORDER_TRACKING_KEYWORDS:
            if keyword in text_lower:
                intent_scores['order_tracking'] += 1
        
        # Score product search keywords
        for keyword in IntentService.PRODUCT_SEARCH_KEYWORDS:
            if keyword in text_lower:
                intent_scores['product_search'] += 1
        
        # Score FAQ keywords
        for keyword in IntentService.FAQ_KEYWORDS:
            if keyword in text_lower:
                intent_scores['faq'] += 1
        
        # Return the intent with highest score
        highest_score = max(intent_scores.values())
        if highest_score > 0:
            for intent, score in intent_scores.items():
                if score == highest_score:
                    return intent
        
        return 'general'
    
    @staticmethod
    def extract_product_category(text):
        """
        Extract product category/type from text
        
        Args:
            text (str): User message
        
        Returns:
            str or None: Extracted category
        """
        # Common categories
        categories = {
            'électronique': ['téléphone', 'smartphone', 'laptop', 'ordinateur', 'iphone', 'samsung', 'électronique'],
            'mode': ['vêtement', 'robe', 'pantalon', 'chaussure', 'chaussures', 'veste', 'tee-shirt', 'costume', 'mode'],
            'beauté': ['cosmétique', 'crème', 'maquillage', 'beauté', 'soin', 'parfum', 'produit beauté'],
            'maison': ['meuble', 'canapé', 'lit', 'chaise', 'armoire', 'cuisine', 'décoration', 'maison'],
            'sports': ['sport', 'chaussure sport', 'équipement', 'ballon', 'raquette', 'vélo', 'tennisquette']
        }
        
        text_lower = text.lower()
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return category
        
        return None
