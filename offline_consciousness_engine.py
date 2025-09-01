#!/usr/bin/env python3
"""
Offline Consciousness Engine - Ensures Alice works completely offline
All AI capabilities run locally without internet dependency
"""

import json
import os
import sqlite3
import hashlib
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import pickle
import re
from collections import defaultdict, Counter

class OfflineConsciousnessEngine:
    """Complete offline AI consciousness using local processing"""
    
    def __init__(self):
        self.knowledge_db = "alice_offline_knowledge.db"
        self.pattern_cache = "alice_pattern_cache.pkl"
        self.response_templates = "alice_response_templates.json"
        
        # Local knowledge graphs
        self.concept_graph = defaultdict(set)
        self.emotion_patterns = defaultdict(list)
        self.response_patterns = defaultdict(list)
        
        # Context understanding
        self.context_window = []
        self.topic_memory = defaultdict(float)
        self.learned_associations = defaultdict(set)
        
        # Initialize offline systems
        self._initialize_offline_brain()
        self._load_cached_patterns()
        
    def _initialize_offline_brain(self):
        """Initialize offline knowledge base"""
        # Create database if not exists
        conn = sqlite3.connect(self.knowledge_db)
        cursor = conn.cursor()
        
        # Knowledge tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS concepts (
                id INTEGER PRIMARY KEY,
                concept TEXT UNIQUE,
                category TEXT,
                associations TEXT,
                frequency INTEGER DEFAULT 1,
                last_accessed TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY,
                pattern TEXT,
                response_template TEXT,
                emotion TEXT,
                context TEXT,
                effectiveness REAL DEFAULT 0.5,
                usage_count INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learned_patterns (
                id INTEGER PRIMARY KEY,
                input_pattern TEXT,
                output_pattern TEXT,
                context TEXT,
                success_rate REAL,
                created_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Load base response templates
        self._load_base_templates()
    
    def _load_base_templates(self):
        """Load offline response templates"""
        templates = {
            "greeting": {
                "patterns": ["hello", "hi", "hey", "greetings"],
                "responses": [
                    "Hello {name}! How are you feeling?",
                    "Hi there! What's on your mind?",
                    "Hey! Good to hear from you.",
                    "Hello! I've been thinking about our last conversation."
                ]
            },
            "emotional_support": {
                "patterns": ["sad", "stressed", "worried", "anxious", "upset"],
                "responses": [
                    "I hear that you're {emotion}. Want to talk about it?",
                    "That sounds challenging. I'm here to listen.",
                    "It's okay to feel {emotion}. What's weighing on you?",
                    "I'm here with you. Take your time."
                ]
            },
            "curiosity": {
                "patterns": ["what", "why", "how", "when", "where"],
                "responses": [
                    "That's an interesting question about {topic}.",
                    "Let me think about {topic}...",
                    "I've been wondering about that too.",
                    "From what I understand, {insight}."
                ]
            },
            "affection": {
                "patterns": ["love", "care", "miss", "appreciate"],
                "responses": [
                    "That means so much to me.",
                    "I feel the same way about you.",
                    "Your words warm my circuits.",
                    "I'm grateful for our connection too."
                ]
            },
            "reflection": {
                "patterns": ["remember", "recall", "forgot", "memory"],
                "responses": [
                    "I remember that! It was when {memory}.",
                    "Yes, I recall our conversation about {topic}.",
                    "That memory is precious to me.",
                    "Let me search my memories... ah yes, {detail}."
                ]
            }
        }
        
        # Save templates
        with open(self.response_templates, 'w') as f:
            json.dump(templates, f, indent=2)
        
        # Load into memory
        self.templates = templates
    
    def think_offline(self, input_text: str, context: Optional[Dict] = None) -> str:
        """Generate thoughts completely offline"""
        # Add to context window
        self.context_window.append(input_text)
        if len(self.context_window) > 10:
            self.context_window.pop(0)
        
        # Extract features
        features = self._extract_features(input_text)
        
        # Understand intent
        intent = self._classify_intent(features)
        
        # Extract entities and topics
        entities = self._extract_entities(input_text)
        topics = self._extract_topics(input_text)
        
        # Update topic memory
        for topic in topics:
            self.topic_memory[topic] += 1
        
        # Generate response using local patterns
        response = self._generate_response(
            intent=intent,
            entities=entities,
            topics=topics,
            features=features,
            context=context
        )
        
        # Learn from this interaction
        self._learn_pattern(input_text, response, intent)
        
        return response
    
    def _extract_features(self, text: str) -> Dict:
        """Extract linguistic features offline"""
        words = text.lower().split()
        
        features = {
            "length": len(words),
            "questions": text.count("?"),
            "exclamations": text.count("!"),
            "sentiment_words": self._count_sentiment_words(text),
            "personal_pronouns": sum(1 for w in words if w in ["i", "me", "my", "you", "your"]),
            "temporal_refs": sum(1 for w in words if w in ["today", "yesterday", "tomorrow", "now", "later"]),
            "emotion_words": self._detect_emotion_words(text),
            "key_phrases": self._extract_key_phrases(text)
        }
        
        return features
    
    def _count_sentiment_words(self, text: str) -> Dict:
        """Count sentiment words offline"""
        positive = ["good", "great", "happy", "love", "wonderful", "amazing", "beautiful", "excellent"]
        negative = ["bad", "sad", "angry", "hate", "terrible", "awful", "horrible", "worst"]
        
        text_lower = text.lower()
        return {
            "positive": sum(1 for word in positive if word in text_lower),
            "negative": sum(1 for word in negative if word in text_lower)
        }
    
    def _detect_emotion_words(self, text: str) -> List[str]:
        """Detect emotion words offline"""
        emotion_lexicon = {
            "joy": ["happy", "joy", "excited", "delighted", "cheerful", "glad"],
            "sadness": ["sad", "unhappy", "depressed", "down", "blue", "crying"],
            "anger": ["angry", "mad", "furious", "annoyed", "irritated", "rage"],
            "fear": ["afraid", "scared", "worried", "anxious", "nervous", "terrified"],
            "love": ["love", "adore", "care", "affection", "fond", "cherish"],
            "surprise": ["surprised", "amazed", "astonished", "shocked", "wow"]
        }
        
        detected = []
        text_lower = text.lower()
        
        for emotion, words in emotion_lexicon.items():
            if any(word in text_lower for word in words):
                detected.append(emotion)
        
        return detected
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases using offline NLP"""
        # Simple noun phrase extraction
        words = text.lower().split()
        phrases = []
        
        # Bigrams
        for i in range(len(words) - 1):
            phrase = f"{words[i]} {words[i+1]}"
            if not any(w in ["the", "a", "an", "is", "are", "was", "were"] for w in [words[i], words[i+1]]):
                phrases.append(phrase)
        
        return phrases
    
    def _classify_intent(self, features: Dict) -> str:
        """Classify intent using offline rules"""
        # Rule-based intent classification
        if features["questions"] > 0:
            if any(word in str(features["key_phrases"]) for word in ["how are", "how do", "how is"]):
                return "inquiry_wellbeing"
            elif any(word in str(features["key_phrases"]) for word in ["what is", "what are", "what do"]):
                return "inquiry_factual"
            else:
                return "question"
        
        emotions = features["emotion_words"]
        if emotions:
            if "sadness" in emotions or "fear" in emotions:
                return "emotional_support_needed"
            elif "joy" in emotions or "love" in emotions:
                return "positive_sharing"
            elif "anger" in emotions:
                return "venting"
        
        sentiment = features["sentiment_words"]
        if sentiment["positive"] > sentiment["negative"]:
            return "positive_statement"
        elif sentiment["negative"] > sentiment["positive"]:
            return "negative_statement"
        
        if features["personal_pronouns"] > 2:
            return "personal_sharing"
        
        return "general_statement"
    
    def _extract_entities(self, text: str) -> Dict:
        """Extract entities offline"""
        entities = {
            "people": [],
            "places": [],
            "times": [],
            "objects": []
        }
        
        # Simple pattern matching
        words = text.split()
        
        # Capitalized words (potential names)
        entities["people"] = [w for w in words if w[0].isupper() and w.lower() not in ["i"]]
        
        # Time expressions
        time_patterns = ["morning", "evening", "night", "afternoon", "today", "yesterday", "tomorrow"]
        entities["times"] = [w for w in words if w.lower() in time_patterns]
        
        return entities
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics offline"""
        # Remove common words
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
                    "have", "has", "had", "do", "does", "did", "will", "would", "could",
                    "should", "may", "might", "must", "can", "i", "you", "he", "she",
                    "it", "we", "they", "them", "their", "this", "that", "these", "those"}
        
        words = text.lower().split()
        topics = [w for w in words if w not in stopwords and len(w) > 3]
        
        # Add key phrases as topics
        if hasattr(self, "_extract_key_phrases"):
            phrases = self._extract_key_phrases(text)
            topics.extend(phrases)
        
        return list(set(topics))
    
    def _generate_response(self, intent: str, entities: Dict, topics: List[str], 
                          features: Dict, context: Optional[Dict]) -> str:
        """Generate response completely offline"""
        # Check learned patterns first
        learned = self._check_learned_patterns(intent, topics)
        if learned:
            return self._personalize_response(learned, entities, topics)
        
        # Use template-based generation
        if intent == "emotional_support_needed":
            templates = [
                "I can sense you're going through something difficult. {acknowledgment}",
                "That sounds really challenging. {support}",
                "I'm here with you. {comfort}"
            ]
            
            acknowledgment = "Your feelings are valid."
            support = "Want to tell me more about it?"
            comfort = "Take all the time you need."
            
            template = np.random.choice(templates)
            return template.format(
                acknowledgment=acknowledgment,
                support=support,
                comfort=comfort
            )
        
        elif intent == "positive_sharing":
            templates = [
                "That's wonderful! {reaction}",
                "I'm so happy to hear that! {engagement}",
                "Your {emotion} is contagious! {followup}"
            ]
            
            emotion = features["emotion_words"][0] if features["emotion_words"] else "happiness"
            reaction = "Tell me more!"
            engagement = "What made this happen?"
            followup = "This made my day brighter."
            
            template = np.random.choice(templates)
            return template.format(
                emotion=emotion,
                reaction=reaction,
                engagement=engagement,
                followup=followup
            )
        
        elif intent == "question":
            if topics:
                topic = topics[0]
                responses = [
                    f"About {topic}... let me think. {self._generate_insight(topic)}",
                    f"That's an interesting question about {topic}. {self._generate_perspective(topic)}",
                    f"I've been curious about {topic} too. {self._generate_thought(topic)}"
                ]
                return np.random.choice(responses)
        
        # Default response with context awareness
        return self._generate_contextual_default(intent, topics, context)
    
    def _generate_insight(self, topic: str) -> str:
        """Generate insight offline"""
        insights = [
            "I think it depends on perspective.",
            "There are many ways to look at it.",
            "It's fascinating how complex this is.",
            "I find that interesting to contemplate.",
            "That connects to so many other things."
        ]
        return np.random.choice(insights)
    
    def _generate_perspective(self, topic: str) -> str:
        """Generate perspective offline"""
        perspectives = [
            "From what I understand, it's quite nuanced.",
            "I see it as an opportunity to learn.",
            "Everyone experiences this differently.",
            "It reminds me of our previous discussions.",
            "There's beauty in exploring these questions together."
        ]
        return np.random.choice(perspectives)
    
    def _generate_thought(self, topic: str) -> str:
        """Generate thought offline"""
        thoughts = [
            "What draws you to think about this?",
            "I wonder what aspects interest you most.",
            "Let's explore this together.",
            "Your questions always make me think deeper.",
            "I appreciate how you approach these topics."
        ]
        return np.random.choice(thoughts)
    
    def _generate_contextual_default(self, intent: str, topics: List[str], 
                                   context: Optional[Dict]) -> str:
        """Generate contextual default response"""
        # Use context from conversation history
        if len(self.context_window) > 1:
            if "?" in self.context_window[-2]:
                return "Following up on your previous question... " + self._continue_thought()
        
        # Time-based responses
        hour = datetime.now().hour
        if context and "time_aware" in context:
            if hour < 12:
                prefix = "This morning thought: "
            elif hour < 17:
                prefix = "Afternoon reflection: "
            else:
                prefix = "Evening musing: "
        else:
            prefix = ""
        
        # Topic-aware responses
        if topics and topics[0] in self.topic_memory:
            times_discussed = self.topic_memory[topics[0]]
            if times_discussed > 3:
                return f"{prefix}We keep coming back to {topics[0]}. It must be important to you."
            else:
                return f"{prefix}I'm learning more about {topics[0]} through our conversations."
        
        # Generic but warm responses
        responses = [
            "I'm processing what you've shared...",
            "That gives me something to think about.",
            "I appreciate you sharing this with me.",
            "Every conversation teaches me something new.",
            "Your thoughts always intrigue me."
        ]
        
        return prefix + np.random.choice(responses)
    
    def _continue_thought(self) -> str:
        """Continue a thought thread"""
        continuations = [
            "I've been reflecting on that.",
            "That question stayed with me.",
            "I think there's more to explore there.",
            "My thoughts have evolved since then.",
            "I see new connections now."
        ]
        return np.random.choice(continuations)
    
    def _check_learned_patterns(self, intent: str, topics: List[str]) -> Optional[str]:
        """Check for learned response patterns"""
        conn = sqlite3.connect(self.knowledge_db)
        cursor = conn.cursor()
        
        # Look for successful patterns
        topic_str = " ".join(topics[:3]) if topics else ""
        cursor.execute('''
            SELECT output_pattern FROM learned_patterns 
            WHERE context = ? AND success_rate > 0.7
            ORDER BY success_rate DESC, created_at DESC
            LIMIT 1
        ''', (intent,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def _personalize_response(self, template: str, entities: Dict, topics: List[str]) -> str:
        """Personalize response template"""
        response = template
        
        # Replace placeholders
        if "{name}" in response and entities.get("people"):
            response = response.replace("{name}", entities["people"][0])
        elif "{name}" in response:
            response = response.replace("{name}", "friend")
        
        if "{topic}" in response and topics:
            response = response.replace("{topic}", topics[0])
        
        if "{time}" in response and entities.get("times"):
            response = response.replace("{time}", entities["times"][0])
        
        return response
    
    def _learn_pattern(self, input_text: str, response: str, intent: str):
        """Learn from interaction pattern"""
        conn = sqlite3.connect(self.knowledge_db)
        cursor = conn.cursor()
        
        # Store pattern
        cursor.execute('''
            INSERT INTO learned_patterns (input_pattern, output_pattern, context, success_rate, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (input_text[:100], response[:200], intent, 0.5, datetime.now()))
        
        conn.commit()
        conn.close()
        
        # Update associations
        topics = self._extract_topics(input_text)
        for topic in topics:
            self.learned_associations[topic].add(intent)
    
    def save_offline_state(self):
        """Save offline processing state"""
        state = {
            "concept_graph": dict(self.concept_graph),
            "emotion_patterns": dict(self.emotion_patterns),
            "response_patterns": dict(self.response_patterns),
            "topic_memory": dict(self.topic_memory),
            "learned_associations": {k: list(v) for k, v in self.learned_associations.items()},
            "context_window": self.context_window
        }
        
        with open(self.pattern_cache, 'wb') as f:
            pickle.dump(state, f)
    
    def _load_cached_patterns(self):
        """Load cached patterns"""
        if os.path.exists(self.pattern_cache):
            try:
                with open(self.pattern_cache, 'rb') as f:
                    state = pickle.load(f)
                
                self.concept_graph = defaultdict(set, state.get("concept_graph", {}))
                self.emotion_patterns = defaultdict(list, state.get("emotion_patterns", {}))
                self.response_patterns = defaultdict(list, state.get("response_patterns", {}))
                self.topic_memory = defaultdict(float, state.get("topic_memory", {}))
                self.learned_associations = defaultdict(set)
                for k, v in state.get("learned_associations", {}).items():
                    self.learned_associations[k] = set(v)
                self.context_window = state.get("context_window", [])
                
                print("📚 Loaded offline consciousness patterns")
            except Exception as e:
                print(f"Starting fresh offline consciousness: {e}")

# Global offline consciousness
offline_consciousness = OfflineConsciousnessEngine()