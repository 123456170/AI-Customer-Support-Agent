"""
AI CUSTOMER SUPPORT AGENT - Python Version
A smart AI agent that handles customer queries, product recommendations, and support
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime

app = Flask(__name__, template_folder='public', static_folder='public', static_url_path='')
CORS(app)

# ============== AI AGENT LOGIC ==============
class CustomerSupportAgent:
    def __init__(self):
        # Product database
        self.products = [
            {'id': 1, 'name': 'Laptop Pro', 'price': 999, 'category': 'electronics', 'rating': 4.5},
            {'id': 2, 'name': 'Wireless Mouse', 'price': 29, 'category': 'electronics', 'rating': 4.2},
            {'id': 3, 'name': 'USB-C Cable', 'price': 15, 'category': 'accessories', 'rating': 4.8},
            {'id': 4, 'name': 'Monitor 4K', 'price': 399, 'category': 'electronics', 'rating': 4.6},
            {'id': 5, 'name': 'Keyboard Mechanical', 'price': 149, 'category': 'electronics', 'rating': 4.7},
            {'id': 6, 'name': 'Phone Stand', 'price': 25, 'category': 'accessories', 'rating': 4.3}
        ]
        
        # Agent conversation history
        self.conversation_history = []
    
    def detect_intent(self, message):
        """Detect what the customer is asking for"""
        lower_msg = message.lower()
        
        if any(word in lower_msg for word in ['recommend', 'suggest', 'best']):
            return 'recommendation_request'
        elif any(word in lower_msg for word in ['price', 'cost', 'cheap', 'expensive']):
            return 'price_inquiry'
        elif any(word in lower_msg for word in ['help', 'problem', 'issue', 'support']):
            return 'support_request'
        elif any(word in lower_msg for word in ['search', 'find', 'show']):
            return 'search_request'
        else:
            return 'general_inquiry'
    
    def extract_category(self, message):
        """Extract product category from message"""
        lower_msg = message.lower()
        
        if any(word in lower_msg for word in ['electronics', 'computer', 'laptop', 'monitor', 'keyboard', 'mouse']):
            return 'electronics'
        elif any(word in lower_msg for word in ['accessory', 'cable', 'stand']):
            return 'accessories'
        
        return None
    
    def extract_budget(self, message):
        """Extract budget from message"""
        import re
        match = re.search(r'\$?(\d+)', message)
        if match:
            return int(match.group(1))
        return None
    
    def search_products(self, query):
        """Search products by name or category"""
        lower_query = query.lower()
        return [p for p in self.products if 
                lower_query in p['name'].lower() or 
                lower_query in p['category'].lower()]
    
    def recommend_by_budget(self, budget):
        """Get products within budget, sorted by rating"""
        affordable = [p for p in self.products if p['price'] <= budget]
        return sorted(affordable, key=lambda x: x['rating'], reverse=True)
    
    def process_query(self, customer_message):
        """Main AI Agent processing - understand and respond"""
        
        # Step 1: Detect what customer wants
        intent = self.detect_intent(customer_message)
        
        # Step 2: Extract information
        category = self.extract_category(customer_message)
        budget = self.extract_budget(customer_message)
        
        # Step 3: Generate response based on intent
        response = {}
        
        if intent == 'recommendation_request':
            if category:
                recommendations = [p for p in self.products if p['category'] == category]
                recommendations = sorted(recommendations, key=lambda x: x['rating'], reverse=True)
            else:
                recommendations = sorted(self.products, key=lambda x: x['rating'], reverse=True)[:3]
            
            response = {
                'intent': intent,
                'message': 'I recommend these products for you:',
                'products': recommendations[:3],
                'confidence': 0.95
            }
        
        elif intent == 'price_inquiry':
            budget = budget or 100
            response = {
                'intent': intent,
                'message': f'Here are products within your budget of ${budget}:',
                'products': self.recommend_by_budget(budget),
                'confidence': 0.90
            }
        
        elif intent == 'search_request':
            results = self.search_products(customer_message)
            if results:
                response = {
                    'intent': intent,
                    'message': f'Found {len(results)} products matching your search:',
                    'products': results,
                    'confidence': 0.88
                }
            else:
                top_products = sorted(self.products, key=lambda x: x['rating'], reverse=True)[:3]
                response = {
                    'intent': intent,
                    'message': 'Sorry, no exact match. Here are our top-rated products:',
                    'products': top_products,
                    'confidence': 0.70
                }
        
        elif intent == 'support_request':
            response = {
                'intent': intent,
                'message': 'I\'m here to help! Common issues: 1) Shipping delays - contact support@company.com 2) Returns - valid within 30 days 3) Technical support - visit our help center. What specific issue can I help you with?',
                'confidence': 0.92
            }
        
        else:  # general_inquiry
            response = {
                'intent': intent,
                'message': 'Thanks for your inquiry! I\'m here to help you find products, answer questions, or assist with your order. What can I do for you?',
                'confidence': 0.80
            }
        
        # Step 4: Store conversation for learning
        self.conversation_history.append({
            'customer_message': customer_message,
            'agent_response': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return response

# Initialize AI Agent
ai_agent = CustomerSupportAgent()

# ============== FLASK ROUTES (API ENDPOINTS) ==============

@app.route('/')
def home():
    """Serve the main page"""
    return app.send_static_file('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Main endpoint: Process customer messages"""
    data = request.get_json()
    message = data.get('message', '').strip()
    
    if not message:
        return jsonify({
            'error': 'Please provide a message',
            'message': 'Please type something to chat with our AI agent'
        })
    
    try:
        response = ai_agent.process_query(message)
        return jsonify(response)
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({
            'error': 'Agent error',
            'message': 'An error occurred while processing your request'
        }), 500

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all available products"""
    return jsonify(ai_agent.products)

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history for analytics"""
    return jsonify(ai_agent.conversation_history)

@app.route('/api/health', methods=['GET'])
def health():
    """Check agent health"""
    return jsonify({
        'status': 'AI Agent is running',
        'timestamp': datetime.now().isoformat(),
        'conversations': len(ai_agent.conversation_history)
    })

# Error handler for static files
@app.route('/<path:path>')
def send_file(path):
    """Serve static files"""
    return app.send_static_file(path)

if __name__ == '__main__':
    print("""
╔════════════════════════════════════════╗
║   AI CUSTOMER SUPPORT AGENT RUNNING    ║
╚════════════════════════════════════════╝

Server: http://localhost:5000
Open your browser and visit:
👉 http://localhost:5000

The AI Agent is ready to help customers!
    """)
    app.run(debug=True, port=5000, use_reloader=False)
