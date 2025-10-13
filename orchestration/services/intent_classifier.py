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
        Classify user query to detect intent (Content-first approach)
        Returns:
            intent_name, agent_route, confidence_score, metadata
        """
        query = query.strip().lower()
        
        # FIRST: Check for content-based intents (highest priority)
        # Fine-tuned keyword rule table (ordered by importance and specificity)
        direct_table = [
            # Code Generation (highest priority for coding tasks)
            (['write code','generate code','build a class','function','make api','generate function','create function','write function','build function','কোড','ফাংশন','প্রোগ্রাম','স্ক্রিপ্ট','লিখো','তৈরি করো','বানাও','ফাংশন লিখো','কোড লিখো','প্রোগ্রাম লিখো'], 'code_generation'),
            
            # Code Review (high priority for analysis tasks)
            (['review','improve','check for bugs','security','optimize','analyze','debug','inspect','audit','fix','refactor','পরীক্ষা করো','বাগ','ত্রুটি','সমস্যা','ভুল','ঠিক করো','সুন্দর করো'], 'code_review'),
            
            # Documentation (medium-high priority for writing tasks)
            (['document','documentation','readme','user guide','api docs','explain','describe','manual','tutorial','guide','ডকুমেন্ট','ব্যাখ্যা','বর্ণনা','ম্যানুয়াল','গাইড'], 'documentation'),
            
            # Testing (high priority for testing tasks)
            (['test','pytest','unit test','integration test','coverage','assertion','validate','verify','check','টেস্ট','পরীক্ষা','যাচাই','চেক'], 'testing'),
            
            # Deployment (medium priority for infrastructure tasks)
            (['deploy','deployment','server','docker','kubernetes','ci/cd','cloud','infrastructure','hosting','publish','ডিপ্লয়','সার্ভার','হোস্টিং','পাবলিশ'], 'deployment'),
        ]
        
        for keywords, agent in direct_table:
            for keyword in keywords:
                if keyword in query:
                    # Find real intent name
                    intent_name = None
                    for config_intent, config_data in self.intents.items():
                        if config_data.get('route') == agent:
                            intent_name = config_intent
                            break
                    return (
                        intent_name or agent, agent, 1.0,
                        {
                            'detection_method': 'content_keyword',
                            'reason': keyword,
                            'priority': 'content_first'
                        }
                    )
        
        # SECOND: Bengali detection (only if no content intent found)
        if self.settings.get('detect_bengali_chars', True) and self.detect_bengali_chars(query):
            # find bengali_* intents first
            for intent_name, intent_data in self.intents.items():
                if 'bengali' in intent_name.lower():
                    return (
                        intent_name, intent_data['route'], 0.8,  # Lower confidence
                        {
                            'detection_method': 'bengali_chars_fallback',
                            'priority': intent_data.get('priority', 10)
                        }
                    )
        # fuzzy+priority fallback (as before)
        intent_scores = []
        for intent_name, intent_data in self.intents.items():
            score = self.calculate_intent_score(query, intent_data)
            intent_scores.append((intent_name, intent_data, score))
        intent_scores.sort(key=lambda x: x[2], reverse=True)
        min_similarity = self.settings.get('min_similarity', 0.6)
        if intent_scores and intent_scores[0][2] >= min_similarity:
            intent_name, intent_data, score = intent_scores[0]
            return (
                intent_name, intent_data['route'], score,
                {
                    'detection_method': 'fuzzy_match',
                    'priority': intent_data.get('priority', 5),
                    'alternatives': [
                        {'intent': name, 'score': s} 
                        for name, _, s in intent_scores[1:3]
                    ]
                }
            )
        fallback_agent = self.settings.get('fallback_agent', 'bengali_nlp')
        return (
            'default', fallback_agent, 0.0,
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

