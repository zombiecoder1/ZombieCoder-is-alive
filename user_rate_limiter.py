"""
User Rate Limiter and Token Management System
Protects against unlimited usage and implements proper user limits
"""

import time
import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)

@dataclass
class UserLimits:
    """User-specific limits and quotas"""
    user_id: str
    api_key: str
    daily_tokens: int = 10000  # Daily token limit
    hourly_tokens: int = 2000  # Hourly token limit
    monthly_tokens: int = 50000  # Monthly token limit
    requests_per_minute: int = 60  # Requests per minute
    requests_per_hour: int = 1000  # Requests per hour
    max_tokens_per_request: int = 4000  # Max tokens per single request
    is_active: bool = True
    tier: str = "free"  # free, premium, enterprise
    created_at: datetime = None
    last_reset: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.last_reset is None:
            self.last_reset = datetime.now()

@dataclass
class UsageStats:
    """Real-time usage statistics"""
    tokens_used_today: int = 0
    tokens_used_this_hour: int = 0
    tokens_used_this_month: int = 0
    requests_this_minute: int = 0
    requests_this_hour: int = 0
    last_request_time: datetime = None
    minute_window: deque = None
    hour_window: deque = None

    def __post_init__(self):
        if self.minute_window is None:
            self.minute_window = deque(maxlen=60)  # Last 60 seconds
        if self.hour_window is None:
            self.hour_window = deque(maxlen=3600)  # Last 3600 seconds

class UserRateLimiter:
    """Comprehensive user rate limiting and token management"""
    
    def __init__(self):
        self.user_limits: Dict[str, UserLimits] = {}
        self.usage_stats: Dict[str, UsageStats] = {}
        self.api_key_to_user: Dict[str, str] = {}
        
        # Initialize default users
        self._initialize_default_users()
        
        # Cleanup task
        self.cleanup_task = None
        self.running = False
    
    def _initialize_default_users(self):
        """Initialize default user configurations"""
        default_users = [
            {
                "user_id": "sahon_personal",
                "api_key": "sk-admin-key-456",
                "daily_tokens": 1000000,  # 1M tokens daily
                "hourly_tokens": 100000,  # 100K tokens hourly
                "monthly_tokens": 10000000,  # 10M tokens monthly
                "requests_per_minute": 1000,
                "requests_per_hour": 10000,
                "max_tokens_per_request": 32000,
                "tier": "personal_admin"
            },
            {
                "user_id": "admin",
                "api_key": "sk-admin-key-789",
                "daily_tokens": 100000,
                "hourly_tokens": 20000,
                "monthly_tokens": 500000,
                "requests_per_minute": 120,
                "requests_per_hour": 5000,
                "max_tokens_per_request": 8000,
                "tier": "enterprise"
            },
            {
                "user_id": "premium_user",
                "api_key": "sk-premium-key-789",
                "daily_tokens": 50000,
                "hourly_tokens": 10000,
                "monthly_tokens": 200000,
                "requests_per_minute": 90,
                "requests_per_hour": 3000,
                "max_tokens_per_request": 6000,
                "tier": "premium"
            },
            {
                "user_id": "free_user",
                "api_key": "sk-test-key-123",
                "daily_tokens": 10000,
                "hourly_tokens": 2000,
                "monthly_tokens": 50000,
                "requests_per_minute": 60,
                "requests_per_hour": 1000,
                "max_tokens_per_request": 4000,
                "tier": "free"
            }
        ]
        
        for user_config in default_users:
            user_limits = UserLimits(**user_config)
            self.user_limits[user_config["user_id"]] = user_limits
            self.usage_stats[user_config["user_id"]] = UsageStats()
            self.api_key_to_user[user_config["api_key"]] = user_config["user_id"]
    
    async def start_cleanup(self):
        """Start background cleanup task"""
        if not self.running:
            self.running = True
            self.cleanup_task = asyncio.create_task(self._cleanup_loop())
            logger.info("🧹 User rate limiter cleanup started")
    
    async def stop_cleanup(self):
        """Stop background cleanup task"""
        if self.running and self.cleanup_task:
            self.running = False
            self.cleanup_task.cancel()
            try:
                await self.cleanup_task
            except asyncio.CancelledError:
                pass
            logger.info("🧹 User rate limiter cleanup stopped")
    
    async def _cleanup_loop(self):
        """Background cleanup loop"""
        while self.running:
            try:
                await asyncio.sleep(60)  # Run every minute
                await self._reset_minute_counters()
                
                # Reset hourly counters every hour
                if datetime.now().minute == 0:
                    await self._reset_hourly_counters()
                
                # Reset daily counters every day
                if datetime.now().hour == 0 and datetime.now().minute == 0:
                    await self._reset_daily_counters()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in cleanup loop: {e}")
    
    async def _reset_minute_counters(self):
        """Reset minute-based counters"""
        current_time = time.time()
        for user_id, stats in self.usage_stats.items():
            # Remove requests older than 1 minute
            while stats.minute_window and stats.minute_window[0] < current_time - 60:
                stats.minute_window.popleft()
            stats.requests_this_minute = len(stats.minute_window)
    
    async def _reset_hourly_counters(self):
        """Reset hourly counters"""
        for user_id, stats in self.usage_stats.items():
            stats.tokens_used_this_hour = 0
            stats.requests_this_hour = 0
            stats.hour_window.clear()
            logger.info(f"🔄 Reset hourly counters for user {user_id}")
    
    async def _reset_daily_counters(self):
        """Reset daily counters"""
        for user_id, stats in self.usage_stats.items():
            stats.tokens_used_today = 0
            logger.info(f"🔄 Reset daily counters for user {user_id}")
    
    def get_user_from_api_key(self, api_key: str) -> Optional[str]:
        """Get user ID from API key"""
        return self.api_key_to_user.get(api_key)
    
    async def validate_request(self, api_key: str, request_tokens: int) -> Dict[str, Any]:
        """Validate if request is within limits"""
        user_id = self.get_user_from_api_key(api_key)
        
        if not user_id:
            return {
                "valid": False,
                "error": "Invalid API key",
                "error_code": "INVALID_API_KEY"
            }
        
        user_limits = self.user_limits.get(user_id)
        usage_stats = self.usage_stats.get(user_id)
        
        if not user_limits or not usage_stats:
            return {
                "valid": False,
                "error": "User configuration not found",
                "error_code": "USER_NOT_FOUND"
            }
        
        if not user_limits.is_active:
            return {
                "valid": False,
                "error": "User account is inactive",
                "error_code": "ACCOUNT_INACTIVE"
            }
        
        # BYPASS ALL LIMITS FOR OWNER TIER OR UNLIMITED FLAG
        if hasattr(user_limits, 'unlimited') and user_limits.unlimited:
            return {
                "valid": True,
                "user_id": user_id,
                "user_limits": user_limits,
                "usage_stats": usage_stats,
                "bypassed": True
            }
        
        if user_limits.tier == "owner":
            return {
                "valid": True,
                "user_id": user_id,
                "user_limits": user_limits,
                "usage_stats": usage_stats,
                "bypassed": True
            }
        
        # Check request token limit
        if request_tokens > user_limits.max_tokens_per_request:
            return {
                "valid": False,
                "error": f"Request exceeds max tokens per request ({user_limits.max_tokens_per_request})",
                "error_code": "TOKEN_LIMIT_EXCEEDED"
            }
        
        # Check daily token limit
        if usage_stats.tokens_used_today + request_tokens > user_limits.daily_tokens:
            return {
                "valid": False,
                "error": f"Daily token limit exceeded ({user_limits.daily_tokens})",
                "error_code": "DAILY_LIMIT_EXCEEDED"
            }
        
        # Check hourly token limit
        if usage_stats.tokens_used_this_hour + request_tokens > user_limits.hourly_tokens:
            return {
                "valid": False,
                "error": f"Hourly token limit exceeded ({user_limits.hourly_tokens})",
                "error_code": "HOURLY_LIMIT_EXCEEDED"
            }
        
        # Check monthly token limit
        if usage_stats.tokens_used_this_month + request_tokens > user_limits.monthly_tokens:
            return {
                "valid": False,
                "error": f"Monthly token limit exceeded ({user_limits.monthly_tokens})",
                "error_code": "MONTHLY_LIMIT_EXCEEDED"
            }
        
        # Check requests per minute
        if usage_stats.requests_this_minute >= user_limits.requests_per_minute:
            return {
                "valid": False,
                "error": f"Requests per minute limit exceeded ({user_limits.requests_per_minute})",
                "error_code": "RATE_LIMIT_EXCEEDED"
            }
        
        # Check requests per hour
        if usage_stats.requests_this_hour >= user_limits.requests_per_hour:
            return {
                "valid": False,
                "error": f"Requests per hour limit exceeded ({user_limits.requests_per_hour})",
                "error_code": "HOURLY_RATE_LIMIT_EXCEEDED"
            }
        
        return {
            "valid": True,
            "user_id": user_id,
            "user_limits": user_limits,
            "usage_stats": usage_stats
        }
    
    async def record_usage(self, api_key: str, tokens_used: int):
        """Record token usage for a user"""
        user_id = self.get_user_from_api_key(api_key)
        if not user_id:
            return
        
        usage_stats = self.usage_stats.get(user_id)
        if not usage_stats:
            return
        
        current_time = time.time()
        
        # Update token usage
        usage_stats.tokens_used_today += tokens_used
        usage_stats.tokens_used_this_hour += tokens_used
        usage_stats.tokens_used_this_month += tokens_used
        
        # Update request counters
        usage_stats.requests_this_minute += 1
        usage_stats.requests_this_hour += 1
        usage_stats.last_request_time = datetime.now()
        
        # Add to time windows
        usage_stats.minute_window.append(current_time)
        usage_stats.hour_window.append(current_time)
        
        logger.info(f"📊 Recorded usage for {user_id}: {tokens_used} tokens")
    
    def get_usage_stats(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Get usage statistics for a user"""
        user_id = self.get_user_from_api_key(api_key)
        if not user_id:
            return None
        
        user_limits = self.user_limits.get(user_id)
        usage_stats = self.usage_stats.get(user_id)
        
        if not user_limits or not usage_stats:
            return None
        
        return {
            "user_id": user_id,
            "tier": user_limits.tier,
            "limits": {
                "daily_tokens": user_limits.daily_tokens,
                "hourly_tokens": user_limits.hourly_tokens,
                "monthly_tokens": user_limits.monthly_tokens,
                "requests_per_minute": user_limits.requests_per_minute,
                "requests_per_hour": user_limits.requests_per_hour,
                "max_tokens_per_request": user_limits.max_tokens_per_request
            },
            "usage": {
                "tokens_used_today": usage_stats.tokens_used_today,
                "tokens_used_this_hour": usage_stats.tokens_used_this_hour,
                "tokens_used_this_month": usage_stats.tokens_used_this_month,
                "requests_this_minute": usage_stats.requests_this_minute,
                "requests_this_hour": usage_stats.requests_this_hour
            },
            "remaining": {
                "daily_tokens": user_limits.daily_tokens - usage_stats.tokens_used_today,
                "hourly_tokens": user_limits.hourly_tokens - usage_stats.tokens_used_this_hour,
                "monthly_tokens": user_limits.monthly_tokens - usage_stats.tokens_used_this_month,
                "requests_this_minute": user_limits.requests_per_minute - usage_stats.requests_this_minute,
                "requests_this_hour": user_limits.requests_per_hour - usage_stats.requests_this_hour
            }
        }
    
    def add_user(self, user_config: Dict[str, Any]) -> bool:
        """Add a new user"""
        try:
            # Handle unlimited flag
            user_config_copy = user_config.copy()
            unlimited = user_config_copy.pop("unlimited", False)
            user_limits = UserLimits(**user_config_copy)
            if unlimited:
                user_limits.unlimited = True
            self.user_limits[user_config["user_id"]] = user_limits
            self.usage_stats[user_config["user_id"]] = UsageStats()
            self.api_key_to_user[user_config["api_key"]] = user_config["user_id"]
            logger.info(f"✅ Added new user: {user_config['user_id']} (unlimited: {unlimited})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to add user: {e}")
            return False
    
    def update_user_limits(self, user_id: str, new_limits: Dict[str, Any]) -> bool:
        """Update user limits"""
        if user_id not in self.user_limits:
            return False
        
        try:
            user_limits = self.user_limits[user_id]
            for key, value in new_limits.items():
                if hasattr(user_limits, key):
                    setattr(user_limits, key, value)
            logger.info(f"✅ Updated limits for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to update user limits: {e}")
            return False

# Global instance
user_rate_limiter = UserRateLimiter()
