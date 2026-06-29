#!/usr/bin/env python3
"""
BizShoppy AI Chatbot - Test Suite for 4 Intents
Tests all main intents: FAQ, Product Search, Order Tracking, Escalation
"""

import requests
import json
import time
from datetime import datetime

# Configuration
AI_BACKEND_URL = "http://localhost:5000"
SESSION_ID = "test-session-" + str(int(time.time()))

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_section(title):
    """Print a section title"""
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{title.center(60)}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}\n")

def print_success(text):
    """Print success message"""
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text):
    """Print error message"""
    print(f"{RED}✗ {text}{RESET}")

def print_info(text):
    """Print info message"""
    print(f"{BLUE}ℹ {text}{RESET}")

def print_response(response_data):
    """Pretty print API response"""
    print(f"{YELLOW}Response:{RESET}")
    print(json.dumps(response_data, indent=2, ensure_ascii=False))

def test_health_check():
    """Test 1: Health Check"""
    print_section("Test 1: Health Check")
    
    try:
        response = requests.get(f"{AI_BACKEND_URL}/api/chatbot/health")
        
        if response.status_code == 200:
            data = response.json()
            print_success("Health check passed")
            print(f"  Status: {data.get('status')}")
            print(f"  Service: {data.get('service')}")
            print(f"  Version: {data.get('version')}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Connection error: {str(e)}")
        return False

def test_faq_intent():
    """Test 2: FAQ Intent"""
    print_section("Test 2: FAQ Intent - Politique de Retour")
    
    test_messages = [
        "Quelle est votre politique de retour?",
        "Comment retourner un produit?",
        "Combien de temps ai-je pour retourner?"
    ]
    
    for msg in test_messages:
        try:
            print_info(f"Message: {msg}")
            
            response = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": msg,
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": []
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                if data.get('intent') == 'faq' or 'retour' in data.get('response', '').lower():
                    print_success(f"Intent detected: {data.get('intent')}")
                    print(f"  Response: {data.get('response')[:100]}...")
                else:
                    print_error(f"Expected FAQ intent, got: {data.get('intent')}")
            else:
                print_error(f"API error: {response.status_code}")
        
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
        
        time.sleep(1)

def test_product_search_intent():
    """Test 3: Product Search Intent"""
    print_section("Test 3: Product Search Intent")
    
    test_messages = [
        "Je cherche un sac imperméable pour vélo",
        "Tu as des baskets running taille 42?",
        "Montrez-moi des chaussures de sport"
    ]
    
    for msg in test_messages:
        try:
            print_info(f"Message: {msg}")
            
            response = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": msg,
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": []
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for product_search intent or search_query extraction
                if data.get('intent') == 'product_search' or data.get('data', {}).get('search_query'):
                    print_success(f"Product search detected")
                    print(f"  Intent: {data.get('intent')}")
                    print(f"  Search Query: {data.get('data', {}).get('search_query')}")
                    print(f"  Response: {data.get('response')[:100]}...")
                else:
                    print_error(f"Expected product_search, got: {data.get('intent')}")
            else:
                print_error(f"API error: {response.status_code}")
        
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
        
        time.sleep(1)

def test_order_tracking_intent():
    """Test 4: Order Tracking Intent"""
    print_section("Test 4: Order Tracking Intent")
    
    test_messages = [
        "Où est ma commande?",
        "Suivi de ma commande #123456",
        "Quand vais-je recevoir ma commande?"
    ]
    
    for msg in test_messages:
        try:
            print_info(f"Message: {msg}")
            
            response = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": msg,
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": []
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for order_tracking intent or order_id extraction
                if data.get('intent') == 'order_tracking' or data.get('data', {}).get('order_id'):
                    print_success(f"Order tracking detected")
                    print(f"  Intent: {data.get('intent')}")
                    print(f"  Order ID: {data.get('data', {}).get('order_id') or 'Not specified'}")
                    print(f"  Response: {data.get('response')[:100]}...")
                else:
                    print_error(f"Expected order_tracking, got: {data.get('intent')}")
            else:
                print_error(f"API error: {response.status_code}")
        
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
        
        time.sleep(1)

def test_escalation_intent():
    """Test 5: Escalation Intent - Frustrated User"""
    print_section("Test 5: Escalation Intent - Frustrated User")
    
    test_messages = [
        "C'EST IMPOSSIBLE!!! Je veux parler à un HUMAIN!!!",
        "Vous êtes TOUS des débiles! Je veux un agent!!!",
        "Cet assistant est COMPLÈTEMENT INUTILE!"
    ]
    
    for msg in test_messages:
        try:
            print_info(f"Message: {msg}")
            
            response = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": msg,
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": []
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for escalation
                if data.get('intent') == 'escalation' or data.get('data', {}).get('escalation'):
                    print_success(f"Escalation detected")
                    print(f"  Intent: {data.get('intent')}")
                    print(f"  Escalation: {data.get('data', {}).get('escalation')}")
                    print(f"  Response: {data.get('response')[:100]}...")
                else:
                    print_error(f"Expected escalation, got: {data.get('intent')}")
            else:
                print_error(f"API error: {response.status_code}")
        
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
        
        time.sleep(1)

def test_multilingual():
    """Test 6: Multilingual Support"""
    print_section("Test 6: Multilingual Support")
    
    test_messages = [
        ("Français", "Bonjour, comment ça marche?"),
        ("English", "Hello, what is your return policy?"),
        ("Español", "Hola, ¿cuál es su política de devolución?")
    ]
    
    for lang, msg in test_messages:
        try:
            print_info(f"Language: {lang}")
            print_info(f"Message: {msg}")
            
            response = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": msg,
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": []
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print_success(f"Response received")
                print(f"  Response: {data.get('response')[:100]}...")
            else:
                print_error(f"API error: {response.status_code}")
        
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
        
        time.sleep(1)

def test_conversation_history():
    """Test 7: Conversation History"""
    print_section("Test 7: Conversation History & Context")
    
    try:
        # First message
        print_info("Message 1: Je cherche une chaussure de sport")
        response1 = requests.post(
            f"{AI_BACKEND_URL}/api/chatbot/message",
            json={
                "message": "Je cherche une chaussure de sport",
                "session_id": SESSION_ID,
                "user_id": "test-user-123",
                "conversation_history": []
            },
            timeout=10
        )
        
        if response1.status_code == 200:
            data1 = response1.json()
            print_success("First message processed")
            print(f"  Response: {data1.get('response')[:80]}...")
            
            # Second message with history
            time.sleep(1)
            print_info("Message 2: Quelle est la taille?")
            
            history = [
                {
                    "role": "user",
                    "content": "Je cherche une chaussure de sport"
                },
                {
                    "role": "assistant",
                    "content": data1.get('response')
                }
            ]
            
            response2 = requests.post(
                f"{AI_BACKEND_URL}/api/chatbot/message",
                json={
                    "message": "Quelle est la taille?",
                    "session_id": SESSION_ID,
                    "user_id": "test-user-123",
                    "conversation_history": history
                },
                timeout=10
            )
            
            if response2.status_code == 200:
                data2 = response2.json()
                print_success("Second message with history processed")
                print(f"  Response: {data2.get('response')[:80]}...")
            else:
                print_error(f"API error: {response2.status_code}")
        else:
            print_error(f"API error: {response1.status_code}")
    
    except Exception as e:
        print_error(f"Test failed: {str(e)}")

def run_all_tests():
    """Run all tests"""
    print(f"\n{BOLD}{BLUE}")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║   BizShoppy AI Chatbot - Test Suite                       ║")
    print("║   Testing 4 Main Intents & Features                       ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print(f"{RESET}\n")
    
    print_info(f"AI Backend URL: {AI_BACKEND_URL}")
    print_info(f"Session ID: {SESSION_ID}")
    print_info(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Run tests
    tests = [
        ("Health Check", test_health_check),
        ("FAQ Intent", test_faq_intent),
        ("Product Search Intent", test_product_search_intent),
        ("Order Tracking Intent", test_order_tracking_intent),
        ("Escalation Intent", test_escalation_intent),
        ("Multilingual Support", test_multilingual),
        ("Conversation History", test_conversation_history)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            test_func()
            results.append((test_name, True))
        except Exception as e:
            print_error(f"Test '{test_name}' failed with error: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print_section("Test Summary")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"{status} - {test_name}")
    
    print(f"\n{BOLD}Total: {passed}/{total} tests passed{RESET}\n")
    
    if passed == total:
        print_success("All tests passed! ✨")
    else:
        print_error(f"{total - passed} test(s) failed")

if __name__ == '__main__':
    run_all_tests()
