"""
Prompt Builder Service
Renders prompts using Jinja2 templates with context variables.
"""

import yaml
from jinja2 import Template, Environment, FileSystemLoader
from typing import Dict, Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class PromptBuilder:
    """Build prompts from templates with variable substitution"""
    
    def __init__(self, template_config: str = "config/prompt_templates.yml"):
        # Get orchestration root directory
        orchestration_root = Path(__file__).parent.parent
        self.template_config_path = orchestration_root / template_config
        self.templates = {}
        self.settings = {}
        self.load_templates()
    
    def load_templates(self):
        """Load prompt templates from YAML"""
        try:
            with open(self.template_config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                self.templates = config.get('templates', {})
                self.settings = config.get('settings', {})
            logger.info(f"Loaded {len(self.templates)} prompt templates")
        except Exception as e:
            logger.error(f"Failed to load prompt templates: {e}")
            raise
    
    def reload_templates(self):
        """Reload templates (hot-reload support)"""
        logger.info("Reloading prompt templates...")
        self.load_templates()
    
    def get_template_for_agent(self, agent_key: str, intent: str = None) -> Optional[str]:
        """
        Get appropriate template ID for an agent and intent
        
        Args:
            agent_key: Agent identifier
            intent: Optional intent name for specific matching
            
        Returns:
            Template ID or None
        """
        # Try to find agent-specific template
        for template_id, template_data in self.templates.items():
            if template_data.get('agent') == agent_key:
                # If intent specified, try to match description
                if intent and intent in template_data.get('description', '').lower():
                    return template_id
                # Return first matching agent template
                if not intent:
                    return template_id
        
        # Fallback to default template
        default_template = self.settings.get('default_template')
        if default_template and default_template in self.templates:
            return default_template
        
        # Return any first template as last resort
        if self.templates:
            return list(self.templates.keys())[0]
        
        return None
    
    def build_prompt(
        self,
        template_id: str,
        user_query: str,
        context_docs: str = "",
        agent_name: str = "",
        **kwargs
    ) -> str:
        """
        Build a prompt from template with variable substitution
        
        Args:
            template_id: Template identifier (e.g., T001_CODE_GENERATION)
            user_query: User's query/request
            context_docs: Optional context from RAG or other sources
            agent_name: Name of the agent being called
            **kwargs: Additional template variables
            
        Returns:
            Rendered prompt string
        """
        template_data = self.templates.get(template_id)
        if not template_data:
            logger.warning(f"Template not found: {template_id}, using plain query")
            return user_query
        
        template_string = template_data.get('template', '')
        if not template_string:
            logger.warning(f"Empty template: {template_id}")
            return user_query
        
        try:
            # Create Jinja2 template
            template = Template(template_string)
            
            # Prepare context variables
            context = {
                'user_query': user_query,
                'context_docs': context_docs,
                'agent_name': agent_name,
                **kwargs
            }
            
            # Apply max context length if specified
            max_length = self.settings.get('max_context_length', 2000)
            if context_docs and len(context_docs) > max_length:
                context['context_docs'] = context_docs[:max_length] + "...(truncated)"
            
            # Render template
            rendered = template.render(**context)
            
            logger.info(f"Rendered template {template_id} for agent {agent_name}")
            return rendered.strip()
            
        except Exception as e:
            logger.error(f"Failed to render template {template_id}: {e}")
            return user_query
    
    def build_prompt_auto(
        self,
        agent_key: str,
        user_query: str,
        intent: str = None,
        context_docs: str = "",
        **kwargs
    ) -> str:
        """
        Auto-select and build prompt for agent
        
        Args:
            agent_key: Agent identifier
            user_query: User's query
            intent: Optional intent for template matching
            context_docs: Optional context
            **kwargs: Additional variables
            
        Returns:
            Rendered prompt string
        """
        # Get appropriate template
        template_id = self.get_template_for_agent(agent_key, intent)
        
        if not template_id:
            logger.warning(f"No template found for agent {agent_key}, using plain query")
            return user_query
        
        # Get agent name from template or use key
        template_data = self.templates.get(template_id, {})
        agent_name = template_data.get('agent', agent_key)
        
        # Build prompt
        return self.build_prompt(
            template_id=template_id,
            user_query=user_query,
            context_docs=context_docs,
            agent_name=agent_name,
            **kwargs
        )
    
    def get_all_templates(self) -> Dict:
        """Get all configured templates"""
        return self.templates
    
    def get_template_info(self, template_id: str) -> Optional[Dict]:
        """Get information about a specific template"""
        return self.templates.get(template_id)
    
    def list_templates_for_agent(self, agent_key: str) -> list[str]:
        """List all template IDs for a specific agent"""
        return [
            template_id 
            for template_id, data in self.templates.items()
            if data.get('agent') == agent_key
        ]


# Singleton instance
_builder = None

def get_prompt_builder() -> PromptBuilder:
    """Get or create prompt builder singleton"""
    global _builder
    if _builder is None:
        _builder = PromptBuilder()
    return _builder

