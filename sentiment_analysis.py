# sentiment_analysis.py
"""
WhatsApp Message Sentiment Analysis Module
Author: Your Name
"""

from textblob import TextBlob
import pandas as pd
from datetime import datetime
import json

class SentimentAnalyzer:
    def __init__(self):
        self.sentiment_history = []
    
    def analyze_message(self, message, user_id=None):
        """
        Single message ka sentiment analyze kar
        """
        try:
            # TextBlob se sentiment nikaal
            blob = TextBlob(message)
            polarity = blob.sentiment.polarity  # -1 to 1
            subjectivity = blob.sentiment.subjectivity  # 0 to 1
            
            # Sentiment category decide kar
            if polarity > 0.1:
                sentiment = "positive"
                emoji = "😊"
            elif polarity < -0.1:
                sentiment = "negative" 
                emoji = "😢"
            else:
                sentiment = "neutral"
                emoji = "😐"
            
            # Result prepare kar
            result = {
                "message": message,
                "sentiment": sentiment,
                "polarity": round(polarity, 2),
                "subjectivity": round(subjectivity, 2),
                "emoji": emoji,
                "timestamp": datetime.now().isoformat(),
                "user_id": user_id
            }
            
            # History mein save kar
            self.sentiment_history.append(result)
            
            return result
            
        except Exception as e:
            return {
                "error": str(e),
                "sentiment": "neutral",
                "message": message
            }
    
    def get_user_sentiment_trend(self, user_id, last_n_messages=5):
        """
        User ke last N messages ka trend dekh
        """
        user_messages = [
            msg for msg in self.sentiment_history 
            if msg.get("user_id") == user_id
        ]
        
        if len(user_messages) < 2:
            return "insufficient_data"
        
        recent_messages = user_messages[-last_n_messages:]
        avg_polarity = sum([msg["polarity"] for msg in recent_messages]) / len(recent_messages)
        
        if avg_polarity > 0.2:
            return "improving"
        elif avg_polarity < -0.2:
            return "declining"
        else:
            return "stable"
    
    def suggest_response_tone(self, sentiment_result):
        """
        Sentiment ke basis pe response tone suggest kar (English suggestions)
        """
        sentiment = sentiment_result["sentiment"]
        polarity = sentiment_result["polarity"]
        
        if sentiment == "negative":
            if polarity < -0.5:
                return {
                    "tone": "very_supportive",
                    "suggestion": "Customer is very upset, handle with extra care and empathy"
                }
            else:
                return {
                    "tone": "supportive", 
                    "suggestion": "Customer has some concerns, provide helpful and understanding response"
                }
        elif sentiment == "positive":
            return {
                "tone": "enthusiastic",
                "suggestion": "Customer is happy, maintain positive energy and engagement"
            }
        else:
            return {
                "tone": "professional",
                "suggestion": "Neutral message, respond with professional and friendly tone"
            }
    
    def get_response_template(self, sentiment_result):
        """
        Ready-to-use response templates
        """
        sentiment = sentiment_result["sentiment"]
        
        templates = {
            "positive": [
                "That's wonderful to hear! 😊",
                "We're thrilled you're happy with our service! 🎉",
                "Thank you for the positive feedback! ✨"
            ],
            "negative": [
                "I'm sorry you're experiencing issues. Let me help you right away! 🤝",
                "I understand your frustration. How can I make this better for you? 💪",
                "Thank you for bringing this to our attention. Let's resolve this together! 🛠️"
            ],
            "neutral": [
                "Thank you for your message! 📝",
                "How can I assist you today? 👋",
                "I'm here to help with any questions you have! 💬"
            ]
        }
        
        return templates.get(sentiment, templates["neutral"])
    
    def get_marketing_insight(self, sentiment_result):
        """
        Marketing team ke liye insights
        """
        sentiment = sentiment_result["sentiment"]
        polarity = sentiment_result["polarity"]
        
        if sentiment == "positive":
            return {
                "action": "upsell_opportunity",
                "recommendation": "Good time to introduce premium features or ask for referrals"
            }
        elif sentiment == "negative":
            return {
                "action": "damage_control", 
                "recommendation": "Priority support needed, consider discount or compensation"
            }
        else:
            return {
                "action": "engagement_boost",
                "recommendation": "Share helpful content or ask engaging questions"
            }
    
    def save_history_to_file(self, filename="sentiment_history.json"):
        """
        History file mein save kar (optional)
        """
        try:
            with open(filename, "w") as f:
                json.dump(self.sentiment_history, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving history: {e}")
            return False

# Helper functions (direct use ke liye)
def quick_sentiment_check(message):
    """
    Quick sentiment check (simple function)
    """
    analyzer = SentimentAnalyzer()
    return analyzer.analyze_message(message)

def batch_sentiment_analysis(messages_list):
    """
    Multiple messages ka analysis ek saath
    """
    analyzer = SentimentAnalyzer()
    results = []
    
    for msg in messages_list:
        result = analyzer.analyze_message(msg)
        results.append(result)
    
    return results

# Test function
if __name__ == "__main__":
    # Test kar sakte hai
    test_messages = [
        "I love your service! Amazing!",
        "This is terrible, worst experience ever",
        "It's okay, nothing special",
        "Thank you for helping me out"
    ]
    
    analyzer = SentimentAnalyzer()
    
    print("🔍 Testing Sentiment Analysis:")
    print("-" * 60)
    
    for msg in test_messages:
        result = analyzer.analyze_message(msg)
        tone = analyzer.suggest_response_tone(result)
        templates = analyzer.get_response_template(result)
        insights = analyzer.get_marketing_insight(result)
        
        print(f"Message: '{msg}'")
        print(f"Sentiment: {result['sentiment']} {result['emoji']} (Score: {result['polarity']})")
        print(f"Suggested Tone: {tone['tone']}")
        print(f"Suggestion: {tone['suggestion']}")
        print(f"Response Template: {templates[0]}")
        print(f"Marketing Action: {insights['action']}")
        print("-" * 60)