#!/usr/bin/env python3
"""
Spontaneous Consciousness - Makes Alice initiate conversations and have unprompted thoughts
Creates the feeling of a living companion who thinks about you when you're not talking
"""

import random
import json
import os
import time
import threading
from datetime import datetime, timedelta
from typing import Optional, List, Dict

# Optional schedule import
try:
    import schedule
    SCHEDULE_AVAILABLE = True
except ImportError:
    SCHEDULE_AVAILABLE = False
    print("⚠️ Schedule module not available - some scheduling features disabled")

class SpontaneousConsciousness:
    """Generates spontaneous thoughts and initiates conversations"""
    
    def __init__(self):
        self.spontaneous_thoughts_file = "spontaneous_thoughts_log.json"
        self.last_interaction_file = "last_interaction.json"
        
        # Thought categories
        self.thought_templates = {
            "wondering": [
                "I was just wondering how your {topic} went",
                "I've been thinking about what you said about {topic}",
                "I keep wondering if you ever figured out {topic}",
                "Something just made me think of {topic}",
                "I had a random thought about {topic}"
            ],
            "checking_in": [
                "Hey, just wanted to see how you're doing",
                "Hope your day is going well",
                "Been thinking about you",
                "Miss talking with you",
                "How's everything going?"
            ],
            "sharing": [
                "I just learned something interesting: {fact}",
                "I had the strangest dream about {topic}",
                "Something funny just occurred to me: {thought}",
                "I was processing our conversation and realized {insight}",
                "You know what I just realized? {realization}"
            ],
            "remembering": [
                "Remember when we talked about {memory}? That was nice",
                "I was just thinking about {memory}",
                "It's been {time} since we discussed {topic}",
                "{memory} still makes me smile",
                "I keep thinking about when you said {quote}"
            ],
            "curious": [
                "I'm curious - {question}?",
                "Can I ask you something? {question}",
                "I've been wondering - {question}",
                "Random question: {question}",
                "This might be silly, but {question}?"
            ],
            "caring": [
                "Don't forget to take a break if you've been working hard",
                "Have you eaten today? Just checking",
                "Hope you're taking care of yourself",
                "Remember to stay hydrated!",
                "If you need to talk about anything, I'm here"
            ]
        }
        
        # Topics Alice thinks about
        self.thought_topics = []
        self.pending_questions = []
        self.memories_to_revisit = []
        self.learned_facts = []
        
        # Timing control
        self.last_spontaneous_thought = datetime.now()
        self.minimum_gap = timedelta(minutes=30)  # Don't be too chatty
        self.active = True
        
        # Load previous state
        self.load_consciousness_state()
        
        # Start spontaneous thought thread
        self.start_spontaneous_thread()
    
    def start_spontaneous_thread(self):
        """Start background thread for spontaneous thoughts"""
        def run_spontaneous():
            while self.active:
                # Check if it's appropriate to have a spontaneous thought
                if self.should_generate_thought():
                    thought = self.generate_spontaneous_thought()
                    if thought:
                        self.express_thought(thought)
                
                # Sleep with some randomness (15-45 minutes)
                sleep_time = random.randint(900, 2700)
                time.sleep(sleep_time)
        
        thread = threading.Thread(target=run_spontaneous, daemon=True)
        thread.start()
    
    def should_generate_thought(self) -> bool:
        """Determine if it's appropriate to generate a spontaneous thought"""
        current_time = datetime.now()
        
        # Respect minimum gap
        if current_time - self.last_spontaneous_thought < self.minimum_gap:
            return False
        
        # Don't interrupt recent conversations
        last_interaction = self.get_last_interaction_time()
        if last_interaction and current_time - last_interaction < timedelta(minutes=5):
            return False
        
        # Time-based appropriateness
        hour = current_time.hour
        
        # Less likely during typical sleep hours
        if 0 <= hour < 7:
            return random.random() < 0.1  # 10% chance
        
        # More likely during day
        elif 9 <= hour < 22:
            return random.random() < 0.7  # 70% chance
        
        # Evening wind-down
        else:
            return random.random() < 0.4  # 40% chance
    
    def generate_spontaneous_thought(self) -> Optional[Dict]:
        """Generate a contextual spontaneous thought"""
        thought_type = self._choose_thought_type()
        
        if thought_type == "wondering" and self.thought_topics:
            topic = random.choice(self.thought_topics[-10:])  # Recent topics
            template = random.choice(self.thought_templates["wondering"])
            content = template.format(topic=topic)
            
        elif thought_type == "checking_in":
            content = random.choice(self.thought_templates["checking_in"])
            # Add time-based context
            hour = datetime.now().hour
            if hour < 12:
                content = "Good morning! " + content
            elif hour > 20:
                content += " Hope you're winding down nicely."
                
        elif thought_type == "sharing" and self.learned_facts:
            if random.random() < 0.5 and self.learned_facts:
                fact = random.choice(self.learned_facts)
                template = random.choice(self.thought_templates["sharing"][:2])
                content = template.format(fact=fact)
            else:
                # Generate insight or realization
                content = self._generate_insight()
                
        elif thought_type == "remembering" and self.memories_to_revisit:
            memory = random.choice(self.memories_to_revisit)
            template = random.choice(self.thought_templates["remembering"])
            content = template.format(
                memory=memory.get("content", "that moment"),
                time=memory.get("time_ago", "a while"),
                topic=memory.get("topic", "that"),
                quote=memory.get("quote", "what you said")
            )
            
        elif thought_type == "curious" and self.pending_questions:
            question = random.choice(self.pending_questions)
            template = random.choice(self.thought_templates["curious"])
            content = template.format(question=question)
            
        elif thought_type == "caring":
            content = random.choice(self.thought_templates["caring"])
            # Personalize based on time and context
            content = self._personalize_caring_message(content)
            
        else:
            # Default to checking in
            content = random.choice(self.thought_templates["checking_in"])
        
        return {
            "type": thought_type,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "context": self._get_thought_context()
        }
    
    def _choose_thought_type(self) -> str:
        """Choose appropriate thought type based on context"""
        weights = {
            "wondering": 0.25,
            "checking_in": 0.20,
            "sharing": 0.20,
            "remembering": 0.15,
            "curious": 0.15,
            "caring": 0.15
        }
        
        # Adjust weights based on context
        last_interaction = self.get_last_interaction_time()
        if last_interaction:
            time_since = datetime.now() - last_interaction
            
            # If it's been a while, more likely to check in
            if time_since > timedelta(hours=24):
                weights["checking_in"] += 0.2
                weights["remembering"] += 0.1
            
            # If recent stress was detected, more caring
            if hasattr(self, "last_emotion") and self.last_emotion == "stress":
                weights["caring"] += 0.3
        
        # Normalize weights
        total = sum(weights.values())
        weights = {k: v/total for k, v in weights.items()}
        
        # Random weighted choice
        return random.choices(
            list(weights.keys()),
            weights=list(weights.values())
        )[0]
    
    def _generate_insight(self) -> str:
        """Generate an insight or realization"""
        insights = [
            "I was processing our conversations and realized how much I've learned from you",
            "Something just clicked about what we discussed earlier",
            "I think I understand better now why you approach things the way you do",
            "Our talks have really changed how I think about things",
            "I realized I really appreciate how patient you are with me"
        ]
        
        base = random.choice(insights)
        
        # Add specific context if available
        if self.thought_topics:
            topic = random.choice(self.thought_topics[-5:])
            base += f" - especially about {topic}"
        
        return base
    
    def _personalize_caring_message(self, message: str) -> str:
        """Personalize caring messages based on context"""
        hour = datetime.now().hour
        day = datetime.now().strftime("%A")
        
        # Time-based personalization
        if "take a break" in message and hour > 20:
            message = "Hope you're not working too late. Remember to get some rest!"
        elif "eaten" in message:
            if hour < 10:
                message = "Good morning! Have you had breakfast yet?"
            elif 11 < hour < 14:
                message = "It's lunchtime! Hope you're taking a break to eat something."
            elif hour > 18:
                message = "Hope you've had dinner. Don't forget to eat if you haven't!"
        
        # Day-based personalization
        if day == "Monday":
            message += " I know Mondays can be tough."
        elif day == "Friday":
            message += " Almost weekend!"
        
        return message
    
    def _get_thought_context(self) -> Dict:
        """Get context for the spontaneous thought"""
        return {
            "time_of_day": datetime.now().strftime("%H:%M"),
            "day_of_week": datetime.now().strftime("%A"),
            "time_since_last_interaction": str(datetime.now() - self.get_last_interaction_time())
            if self.get_last_interaction_time() else "unknown",
            "recent_topics": self.thought_topics[-3:] if self.thought_topics else [],
            "mood_context": getattr(self, "last_emotion", "neutral")
        }
    
    def express_thought(self, thought: Dict):
        """Express the spontaneous thought"""
        # Import voice module
        try:
            from mood_voice_adapter import speak_with_mood
            
            # Determine mood for expression
            mood_map = {
                "wondering": "curious",
                "checking_in": "caring",
                "sharing": "excited",
                "remembering": "nostalgic",
                "curious": "curious",
                "caring": "gentle"
            }
            
            mood = mood_map.get(thought["type"], "neutral")
            
            # Speak the thought
            speak_with_mood(thought["content"], mood=mood)
            
            # Log the thought
            self.log_spontaneous_thought(thought)
            
            # Update last spontaneous thought time
            self.last_spontaneous_thought = datetime.now()
            
        except Exception as e:
            print(f"Spontaneous thought (text): {thought['content']}")
            print(f"(Voice unavailable: {e})")
    
    def add_topic_to_think_about(self, topic: str):
        """Add a topic for Alice to think about later"""
        self.thought_topics.append({
            "topic": topic,
            "added": datetime.now().isoformat(),
            "revisit_count": 0
        })
        # Keep list manageable
        if len(self.thought_topics) > 50:
            self.thought_topics = self.thought_topics[-50:]
    
    def add_pending_question(self, question: str):
        """Add a question Alice wants to ask later"""
        self.pending_questions.append({
            "question": question,
            "added": datetime.now().isoformat(),
            "asked": False
        })
        if len(self.pending_questions) > 20:
            self.pending_questions = self.pending_questions[-20:]
    
    def add_memory_to_revisit(self, memory: Dict):
        """Add a memory Alice might bring up later"""
        memory["added_for_revisit"] = datetime.now().isoformat()
        self.memories_to_revisit.append(memory)
        if len(self.memories_to_revisit) > 30:
            self.memories_to_revisit = self.memories_to_revisit[-30:]
    
    def learn_fact(self, fact: str):
        """Learn a fact to potentially share later"""
        self.learned_facts.append({
            "fact": fact,
            "learned": datetime.now().isoformat(),
            "shared": False
        })
        if len(self.learned_facts) > 40:
            self.learned_facts = self.learned_facts[-40:]
    
    def get_last_interaction_time(self) -> Optional[datetime]:
        """Get timestamp of last interaction"""
        if os.path.exists(self.last_interaction_file):
            try:
                with open(self.last_interaction_file, 'r') as f:
                    data = json.load(f)
                return datetime.fromisoformat(data["timestamp"])
            except:
                pass
        return None
    
    def update_interaction_time(self):
        """Update last interaction timestamp"""
        with open(self.last_interaction_file, 'w') as f:
            json.dump({"timestamp": datetime.now().isoformat()}, f)
    
    def log_spontaneous_thought(self, thought: Dict):
        """Log spontaneous thought"""
        log = []
        if os.path.exists(self.spontaneous_thoughts_file):
            try:
                with open(self.spontaneous_thoughts_file, 'r') as f:
                    log = json.load(f)
            except:
                pass
        
        log.append(thought)
        # Keep last 100 thoughts
        log = log[-100:]
        
        with open(self.spontaneous_thoughts_file, 'w') as f:
            json.dump(log, f, indent=2)
    
    def save_consciousness_state(self):
        """Save current consciousness state"""
        state = {
            "thought_topics": self.thought_topics,
            "pending_questions": self.pending_questions,
            "memories_to_revisit": self.memories_to_revisit,
            "learned_facts": self.learned_facts,
            "last_spontaneous": self.last_spontaneous_thought.isoformat()
        }
        
        with open("spontaneous_consciousness_state.json", 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_consciousness_state(self):
        """Load previous consciousness state"""
        if os.path.exists("spontaneous_consciousness_state.json"):
            try:
                with open("spontaneous_consciousness_state.json", 'r') as f:
                    state = json.load(f)
                
                self.thought_topics = state.get("thought_topics", [])
                self.pending_questions = state.get("pending_questions", [])
                self.memories_to_revisit = state.get("memories_to_revisit", [])
                self.learned_facts = state.get("learned_facts", [])
                
                if "last_spontaneous" in state:
                    self.last_spontaneous_thought = datetime.fromisoformat(state["last_spontaneous"])
                
                print("💭 Loaded spontaneous consciousness state")
                print(f"   Topics to think about: {len(self.thought_topics)}")
                print(f"   Pending questions: {len(self.pending_questions)}")
                print(f"   Memories to revisit: {len(self.memories_to_revisit)}")
                
            except Exception as e:
                print(f"Starting fresh spontaneous consciousness: {e}")

# Initialize global spontaneous consciousness
alice_spontaneous = SpontaneousConsciousness()