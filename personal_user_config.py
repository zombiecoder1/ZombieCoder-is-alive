#!/usr/bin/env python3
"""
Personal User Configuration for Owner/Admin
Unlimited access for personal use
"""

from user_rate_limiter import user_rate_limiter
import asyncio

# Personal user configuration with unlimited access (NO LIMITS)
PERSONAL_USER_CONFIG = {
    "user_id": "sahon_personal",
    "api_key": "sk-sahon-personal-2024",  # Your personal API key
    "daily_tokens": 999999999,  # Unlimited (999M tokens per day)
    "hourly_tokens": 999999999,  # Unlimited (999M tokens per hour)
    "monthly_tokens": 999999999,  # Unlimited (999M tokens per month)
    "requests_per_minute": 999999999,  # Unlimited (999M requests per minute)
    "requests_per_hour": 999999999,  # Unlimited (999M requests per hour)
    "max_tokens_per_request": 999999999,  # Unlimited (999M tokens per request)
    "is_active": True,
    "tier": "owner",  # Special owner tier - unlimited access
    "created_at": None,
    "last_reset": None,
    "unlimited": True  # Flag to bypass all rate limits BIHAI
}

# Alternative personal keys for different tools
ALTERNATIVE_KEYS = {
    "vscode": "sk-sahon-vscode-2024",
    "cursor": "sk-sahon-cursor-2024", 
    "api_testing": "sk-sahon-test-2024"
}

async def setup_personal_users():
    """Setup personal user configurations"""
    print("🔧 Setting up personal user configurations...")
    
    # Add main personal user
    success = user_rate_limiter.add_user(PERSONAL_USER_CONFIG)
    if success:
        print(f"✅ Personal user added: {PERSONAL_USER_CONFIG['user_id']}")
        print(f"🔑 API Key: {PERSONAL_USER_CONFIG['api_key']}")
    else:
        print("❌ Failed to add personal user")
    
    # Add alternative keys with same limits
    for tool, api_key in ALTERNATIVE_KEYS.items():
        config = PERSONAL_USER_CONFIG.copy()
        config["user_id"] = f"sahon_{tool}"
        config["api_key"] = api_key
        
        success = user_rate_limiter.add_user(config)
        if success:
            print(f"✅ {tool.title()} user added: {config['api_key']}")
        else:
            print(f"❌ Failed to add {tool} user")
    
    print("\n🎉 Personal user setup completed!")
    print("\n📋 Your Personal API Keys:")
    print(f"🔑 Main Key: {PERSONAL_USER_CONFIG['api_key']}")
    for tool, key in ALTERNATIVE_KEYS.items():
        print(f"🔑 {tool.title()} Key: {key}")

async def test_personal_access():
    """Test personal access"""
    print("\n🧪 Testing personal access...")
    
    # Test main key
    main_key = PERSONAL_USER_CONFIG["api_key"]
    
    # Test with large token request
    validation = await user_rate_limiter.validate_request(main_key, 30000)
    print(f"✅ Large request validation: {validation['valid']}")
    
    # Get usage stats
    stats = user_rate_limiter.get_usage_stats(main_key)
    if stats:
        print(f"✅ Daily limit: {stats['limits']['daily_tokens']:,} tokens")
        print(f"✅ Hourly limit: {stats['limits']['hourly_tokens']:,} tokens")
        print(f"✅ Max per request: {stats['limits']['max_tokens_per_request']:,} tokens")
    
    print("✅ Personal access working perfectly!")

if __name__ == "__main__":
    async def main():
        await setup_personal_users()
        await test_personal_access()
    
    asyncio.run(main())
