"""
Intent Classifier Service
Detects user intent from queries using fuzzy matching, keyword detection, and Bengali character detection.
"""

import yaml
import re
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class IntentClassifier:
    def __init__(self, config_path: str = "config/intents.yml"):
        # Get orchestration root directory
        orchestration_root = Path(__file__).parent.parent
        self.config_path = orchestration_root / config_path
        self.intents = {}
        self.settings = {}
        self.load_config()
        
    def load_config(self):
        """Load intent configuration from YAML"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                self.intents = config.get('intents', {})
                self.settings = config.get('settings', {})
            logger.info(f"Loaded {len(self.intents)} intents from config")
        except Exception as e:
            logger.error(f"Failed to load intent config: {e}")
            raise
    
    def reload_config(self):
        """Reload configuration (hot-reload support)"""
        logger.info("Reloading intent configuration...")
        self.load_config()
    
    def detect_bengali_chars(self, text: str) -> bool:
        """Detect if text contains Bengali characters"""
        bengali_pattern = r'[\u0980-\u09FF]'
        return bool(re.search(bengali_pattern, text))
    
    def fuzzy_match(self, text1: str, text2: str) -> float:
        """Calculate fuzzy similarity between two texts (0-1)"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def keyword_match(self, query: str, keywords: List[str]) -> float:
        """Check if any keywords match in query"""
        query_lower = query.lower()
        matches = sum(1 for keyword in keywords if keyword.lower() in query_lower)
        return matches / len(keywords) if keywords else 0
    
    def calculate_intent_score(self, query: str, intent_data: Dict) -> float:
        """Calculate confidence score for an intent"""
        examples = intent_data.get('examples', [])
        priority = intent_data.get('priority', 5)
        
        # Calculate example similarity
        if examples:
            similarities = [self.fuzzy_match(query, example) for example in examples]
            max_similarity = max(similarities)
        else:
            max_similarity = 0
        
        # Keyword matching
        keywords = []
        for example in examples:
            keywords.extend(example.split())
        keyword_score = self.keyword_match(query, keywords)
        
        # Combined score with priority weighting
        base_score = (max_similarity * 0.6) + (keyword_score * 0.4)
        weighted_score = base_score * (priority / 10)
        
        return weighted_score
    
    def classify(self, query: str) -> Tuple[str, str, float, Dict]:
        """
        Classify user query to detect intent
        
        Returns:
            Tuple of (intent_name, agent_route, confidence_score, metadata)
        """
        query = query.strip()
        
        # Check for Bengali characters first (high priority)
        if self.settings.get('detect_bengali_chars', True):
            if self.detect_bengali_chars(query):
                logger.info(f"Detected Bengali characters in query")
                # Find Bengali-specific intents first
                for intent_name, intent_data in self.intents.items():
                    if 'bengali' in intent_name.lower():
                        score = self.calculate_intent_score(query, intent_data)
                        if score > 0.3:  # Lower threshold for Bengali
                            return (
                                intent_name,
                                intent_data['route'],
                                score,
                                {
                                    'detection_method': 'bengali_chars',
                                    'priority': intent_data.get('priority', 5)
                                }
                            )
        
        # Calculate scores for all intents
        intent_scores = []
        for intent_name, intent_data in self.intents.items():
            score = self.calculate_intent_score(query, intent_data)
            intent_scores.append((intent_name, intent_data, score))
        
        # Sort by score
        intent_scores.sort(key=lambda x: x[2], reverse=True)
        
        # Get minimum similarity threshold
        min_similarity = self.settings.get('min_similarity', 0.6)
        
        # Return best match if above threshold
        if intent_scores and intent_scores[0][2] >= min_similarity:
            intent_name, intent_data, score = intent_scores[0]
            return (
                intent_name,
                intent_data['route'],
                score,
                {
                    'detection_method': 'fuzzy_match',
                    'priority': intent_data.get('priority', 5),
                    'alternatives': [
                        {'intent': name, 'score': s} 
                        for name, _, s in intent_scores[1:3]
                    ]
                }
            )
        
        # Fallback to default agent
        fallback_agent = self.settings.get('fallback_agent', 'bengali_nlp')
        logger.warning(f"No confident intent match, using fallback: {fallback_agent}")
        
        return (
            'default',
            fallback_agent,
            0.0,
            {
                'detection_method': 'fallback',
                'reason': 'no_confident_match',
                'top_scores': [
                    {'intent': name, 'score': s} 
                    for name, _, s in intent_scores[:3]
                ]
            }
        )
    
    def get_all_intents(self) -> Dict:
        """Get all configured intents"""
        return self.intents
    
    def get_intent_info(self, intent_name: str) -> Optional[Dict]:
        """Get information about a specific intent"""
        return self.intents.get(intent_name)


# Singleton instance
_classifier = None

def get_classifier() -> IntentClassifier:
    """Get or create intent classifier singleton"""
    global _classifier
    if _classifier is None:
        _classifier = IntentClassifier()
    return _classifier

