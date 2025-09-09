# marketing_helper.py (Fixed version)
from huggingface_hub import InferenceClient
import os
from dotenv import load_dotenv
import time
import random
from transformers import pipeline
import openai
from sentiment_analysis import SentimentAnalyzer  # NEW IMPORT
import json
from datetime import datetime

# Load environment variables
load_dotenv()

# Get API token from environment variables
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize the Hugging Face inference client
client = InferenceClient(token=HF_TOKEN)

# Initialize the local text generation pipeline once
generator = pipeline("text-generation", model="distilgpt2")

# Initialize sentiment analyzer
sentiment_analyzer = SentimentAnalyzer()

# Template messages for fallback scenarios
FALLBACK_TEMPLATES = {
    "positive": [
        "🔥 Since you're loving our service, here's an EXCLUSIVE offer on {product}! Reply INFO to learn more! #VIPCustomer",
        "✨ We noticed you're happy with us! Special reward: {product} at 20% OFF! Reply YES for details.",
        "🌟 Our valued customer deserves the best! Check out our premium {product}! Reply for VIP pricing."
    ],
    "negative": [
        "🤝 We want to make things right! Here's a special offer on {product} as our apology. Reply HELP for support.",
        "💪 Let us prove our commitment to you! Try our {product} with our satisfaction guarantee. Reply for details.",
        "🛠️ We're sorry for any issues! Here's an exclusive deal on {product} to make it up to you."
    ],
    "neutral": [
        "👋 Hope you're doing well! Check out our latest {product} - now available! Reply INFO to learn more.",
        "📢 Exciting news about {product}! Special launch pricing for our WhatsApp community! Reply for details.",
        "⚡ New arrival: {product}! Get yours before they're gone! Reply NOW for early access!"
    ]
}

# NEW: Customer Profile Management
class CustomerProfileManager:
    def __init__(self):
        self.customer_profiles = {}
        self.load_profiles()
    
    def load_profiles(self):
        """Load customer profiles from file"""
        try:
            with open("customer_profiles.json", "r") as f:
                self.customer_profiles = json.load(f)
        except FileNotFoundError:
            self.customer_profiles = {}
    
    def save_profiles(self):
        """Save customer profiles to file"""
        try:
            with open("customer_profiles.json", "w") as f:
                json.dump(self.customer_profiles, f, indent=2)
        except Exception as e:
            print(f"Error saving profiles: {e}")
    
    def update_customer_profile(self, user_id, sentiment_result, phone_number=None):
        """Update customer profile with sentiment data"""
        if user_id not in self.customer_profiles:
            self.customer_profiles[user_id] = {
                "phone_number": phone_number,
                "first_interaction": datetime.now().isoformat(),
                "total_messages": 0,
                "sentiment_history": [],
                "customer_stage": "new",
                "total_purchases": 0,
                "preferred_products": []
            }
        
        profile = self.customer_profiles[user_id]
        profile["total_messages"] += 1
        profile["last_interaction"] = datetime.now().isoformat()
        profile["sentiment_history"].append({
            "sentiment": sentiment_result["sentiment"],
            "polarity": sentiment_result["polarity"],
            "timestamp": sentiment_result["timestamp"]
        })
        
        # Update customer stage based on sentiment history
        self._update_customer_stage(user_id)
        self.save_profiles()
    
    def _update_customer_stage(self, user_id):
        """Determine customer stage based on interaction history"""
        profile = self.customer_profiles[user_id]
        recent_sentiments = profile["sentiment_history"][-5:]
        
        if len(recent_sentiments) < 2:
            return
        
        avg_polarity = sum([s["polarity"] for s in recent_sentiments]) / len(recent_sentiments)
        total_messages = profile["total_messages"]
        
        if avg_polarity < -0.3:
            profile["customer_stage"] = "at_risk"
        elif avg_polarity > 0.4 and total_messages > 5:
            profile["customer_stage"] = "loyal"
        elif total_messages > 3:
            profile["customer_stage"] = "engaged"
        else:
            profile["customer_stage"] = "new"
    
    def get_customer_insights(self, user_id):
        """Get customer insights for marketing decisions"""
        if user_id not in self.customer_profiles:
            return None
        
        profile = self.customer_profiles[user_id]
        recent_sentiments = profile["sentiment_history"][-5:]
        
        return {
            "customer_stage": profile["customer_stage"],
            "total_interactions": profile["total_messages"],
            "recent_sentiment_trend": [s["sentiment"] for s in recent_sentiments],
            "avg_satisfaction": sum([s["polarity"] for s in recent_sentiments]) / len(recent_sentiments) if recent_sentiments else 0,
            "risk_level": "high" if profile["customer_stage"] == "at_risk" else "low"
        }

# Initialize customer manager
customer_manager = CustomerProfileManager()

def analyze_customer_message(user_id, message, phone_number=None):
    """Analyze customer message and update profile"""
    # Get sentiment analysis
    sentiment_result = sentiment_analyzer.analyze_message(message, user_id)
    
    # Update customer profile
    customer_manager.update_customer_profile(user_id, sentiment_result, phone_number)
    
    # Get customer insights
    insights = customer_manager.get_customer_insights(user_id)
    
    return {
        "sentiment": sentiment_result,
        "customer_insights": insights,
        "recommended_action": get_recommended_marketing_action(sentiment_result, insights)
    }

def get_recommended_marketing_action(sentiment_result, customer_insights):
    """Get recommended marketing action based on sentiment and customer stage"""
    sentiment = sentiment_result["sentiment"]
    stage = customer_insights["customer_stage"] if customer_insights else "new"
    
    actions = {
        ("positive", "new"): "welcome_offer",
        ("positive", "engaged"): "upsell_opportunity", 
        ("positive", "loyal"): "premium_features",
        ("negative", "new"): "first_impression_recovery",
        ("negative", "engaged"): "retention_campaign",
        ("negative", "loyal"): "damage_control_vip",
        ("negative", "at_risk"): "win_back_urgent",
        ("neutral", "new"): "engagement_campaign",
        ("neutral", "engaged"): "product_education",
        ("neutral", "loyal"): "loyalty_rewards"
    }
    
    key = (sentiment, stage)
    action = actions.get(key, "standard_marketing")
    
    return {
        "action": action,
        "priority": "urgent" if sentiment == "negative" else "normal",
        "personalization_level": "high" if stage in ["loyal", "at_risk"] else "medium"
    }

def create_sentiment_aware_marketing_message(product_info, user_id, campaign_type="promotion"):
    """Create marketing message based on customer sentiment and profile"""
    
    # Get customer analysis (if available)
    customer_insights = customer_manager.get_customer_insights(user_id)
    
    if not customer_insights:
        # New customer - use neutral approach
        return create_marketing_message(product_info, campaign_type)
    
    sentiment_trend = customer_insights["recent_sentiment_trend"]
    customer_stage = customer_insights["customer_stage"]
    
    # Determine dominant recent sentiment
    if not sentiment_trend:
        dominant_sentiment = "neutral"
    else:
        sentiment_counts = {s: sentiment_trend.count(s) for s in ["positive", "negative", "neutral"]}
        dominant_sentiment = max(sentiment_counts, key=sentiment_counts.get)
    
    # Create personalized prompt based on sentiment and stage
    prompts = {
        ("positive", "loyal"): f"Create an exclusive VIP WhatsApp message for a loyal, happy customer about {product_info}. Make it feel premium and special with emojis.",
        ("positive", "engaged"): f"Create an enthusiastic WhatsApp message for a satisfied customer about {product_info}. Include upselling opportunity with emojis.",
        ("negative", "at_risk"): f"Create a sincere, apologetic WhatsApp message offering {product_info} as a goodwill gesture. Focus on rebuilding trust with emojis.",
        ("negative", "loyal"): f"Create a personalized WhatsApp message for a valued customer who had issues, offering {product_info} with special care and emojis.",
        ("neutral", "new"): f"Create a welcoming WhatsApp message introducing {product_info} to a new customer. Be informative and friendly with emojis."
    }
    
    key = (dominant_sentiment, customer_stage)
    prompt = prompts.get(key, f"Create a WhatsApp marketing message for {product_info} with emojis.")
    
    try:
        message = generate_marketing_text_groq(prompt)
        return message
    except:
        # Fallback to template
        templates = FALLBACK_TEMPLATES.get(dominant_sentiment, FALLBACK_TEMPLATES["neutral"])
        return random.choice(templates).format(product=product_info)

def generate_marketing_text(prompt, max_retries=2):
    """Generate marketing text using local model"""
    try:
        result = generator(
            prompt,
            max_new_tokens=60,
            num_return_sequences=1,
            truncation=True,
            pad_token_id=50256
        )
        text = result[0]['generated_text']
        if text.startswith(prompt):
            text = text[len(prompt):].strip()
        return text
    except Exception as e:
        print(f"Error with local model: {str(e)}")
        template = random.choice(FALLBACK_TEMPLATES["neutral"])
        return template.format(product="our products")

def create_marketing_message(product_info, campaign_type="promotion"):
    """Create a single marketing message"""
    prompt = (
        f"Create a short, engaging WhatsApp marketing message for the following product promotion:\n"
        f"Product: {product_info}\n\n"
        "The message should:\n"
        "- Be brief (under 280 characters)\n"
        "- Include emojis\n"
        "- Have a clear call-to-action\n"
        "- Create urgency\n"
        "- Be friendly and exciting"
    )
    message = generate_marketing_text_groq(prompt)
    if "\n" in message:
        import re
        match = re.search(r'[""](.+?)[""]', message, re.DOTALL)
        if match:
            return match.group(1).strip()
        return message.split('\n')[0].strip()
    return message.strip()

def create_ab_test_variations(product_info, campaign_type="promotion", num_variations=2):
    """Create multiple diverse variations for A/B testing using Groq LLMs"""
    prompts = [
        f"Write a short, urgent WhatsApp marketing message for this product: {product_info}. Use a strong call-to-action, create urgency, and include emojis. Make it sound exciting and exclusive.",
        f"Write a friendly WhatsApp marketing message for this product: {product_info}. Start with a question to spark curiosity, highlight a unique benefit, and include emojis.",
        f"Write a WhatsApp marketing message for this product: {product_info}. Mention how many customers love it (social proof), use a warm tone, and include emojis.",
        f"Write a WhatsApp marketing message for this product: {product_info}. Emphasize a limited-time offer, use a bold statement, and include emojis.",
        f"Write a personalized WhatsApp marketing message for this product: {product_info}. Address the customer directly, make it feel exclusive, and include emojis."
    ]
    variations = []
    for i in range(num_variations):
        prompt = prompts[i % len(prompts)]
        message = generate_marketing_text_groq(prompt)
        variations.append(message)
    return variations

def generate_marketing_text_groq(prompt, model="llama3-8b-8192", max_tokens=120):
    """Generate marketing text using Groq LLMs"""
    if not GROQ_API_KEY:
        print("Groq API key not found.")
        return "API key missing."
    try:
        client = openai.OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.8,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Groq API error: {e}")
        template = random.choice(FALLBACK_TEMPLATES["neutral"])
        return template.format(product="our products")

# Testing function
if __name__ == "__main__":
    print("🧪 Testing Sentiment-Aware Marketing...")
    
    # Simulate customer journey
    test_scenarios = [
        ("user123", "Hi, tell me about your products", "First interaction"),
        ("user123", "I love what I see! This is amazing!", "Positive feedback"),
        ("user456", "Your delivery was terrible, very disappointed", "Negative experience"),
        ("user456", "Thanks for resolving the issue quickly", "Recovery"),
        ("user789", "When will my order arrive?", "Neutral inquiry")
    ]
    
    product = "eco-friendly water bottles that keep drinks cold for 24 hours"
    
    for user_id, message, scenario in test_scenarios:
        print(f"\n--- Scenario: {scenario} ---")
        print(f"Customer Message: '{message}'")
        
        # Analyze customer message
        analysis = analyze_customer_message(user_id, message)
        
        # Create personalized marketing message
        marketing_msg = create_sentiment_aware_marketing_message(product, user_id)
        
        print(f"Sentiment: {analysis['sentiment']['sentiment']} {analysis['sentiment']['emoji']}")
        print(f"Customer Stage: {analysis['customer_insights']['customer_stage'] if analysis['customer_insights'] else 'New'}")
        print(f"Recommended Action: {analysis['recommended_action']['action']}")
        print(f"Personalized Marketing Message: {marketing_msg}")
        print("-" * 60)