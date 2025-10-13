"""
Report Generator Service
Generates execution reports in JSON, TXT, and Markdown formats.
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate execution reports for orchestrator tasks"""
    
    def __init__(self, output_dir: str = "reports"):
        # Get orchestration root directory
        orchestration_root = Path(__file__).parent.parent
        self.output_dir = orchestration_root / output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_report(
        self,
        task_id: str,
        user_query: str,
        intent: str,
        agent_used: str,
        agent_response: Any,
        metadata: Dict[str, Any],
        formats: List[str] = ['json']
    ) -> Dict[str, str]:
        """
        Generate execution report in multiple formats
        
        Args:
            task_id: Unique task identifier
            user_query: Original user query
            intent: Detected intent
            agent_used: Agent that processed the request
            agent_response: Response from agent
            metadata: Additional metadata (timing, scores, etc.)
            formats: List of formats to generate ('json', 'txt', 'md')
            
        Returns:
            Dict mapping format to file path
        """
        # Prepare report data
        report_data = {
            'task_id': task_id,
            'timestamp': datetime.now().isoformat(),
            'user_query': user_query,
            'intent': {
                'name': intent,
                'confidence': metadata.get('intent_confidence', 0.0),
                'detection_method': metadata.get('detection_method', 'unknown')
            },
            'routing': {
                'selected_agent': agent_used,
                'agent_url': metadata.get('agent_url', ''),
                'was_fallback': metadata.get('was_fallback', False),
                'routing_score': metadata.get('routing_score', 0.0)
            },
            'execution': {
                'start_time': metadata.get('start_time', ''),
                'end_time': metadata.get('end_time', ''),
                'duration_ms': metadata.get('duration_ms', 0),
                'success': metadata.get('success', False)
            },
            'response': {
                'content': self._extract_response_content(agent_response),
                'model': metadata.get('model', ''),
                'tokens': metadata.get('tokens', {})
            },
            'metadata': metadata
        }
        
        generated_files = {}
        
        # Generate in requested formats
        if 'json' in formats:
            json_path = self._generate_json(task_id, report_data)
            generated_files['json'] = str(json_path)
        
        if 'txt' in formats:
            txt_path = self._generate_txt(task_id, report_data)
            generated_files['txt'] = str(txt_path)
        
        if 'md' in formats or 'markdown' in formats:
            md_path = self._generate_markdown(task_id, report_data)
            generated_files['markdown'] = str(md_path)
        
        logger.info(f"Generated report for task {task_id} in formats: {list(generated_files.keys())}")
        
        return generated_files
    
    def _extract_response_content(self, response: Any) -> str:
        """Extract content from agent response"""
        if isinstance(response, dict):
            # OpenAI format
            if 'choices' in response and response['choices']:
                message = response['choices'][0].get('message', {})
                return message.get('content', '')
            # Simple format
            if 'content' in response:
                return response['content']
            if 'response' in response:
                return response['response']
        elif isinstance(response, str):
            return response
        
        return str(response)
    
    def _generate_json(self, task_id: str, data: Dict) -> Path:
        """Generate JSON report"""
        filename = f"{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def _generate_txt(self, task_id: str, data: Dict) -> Path:
        """Generate plain text report"""
        filename = f"{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = self.output_dir / filename
        
        content = f"""
╔══════════════════════════════════════════════════════════╗
║           ORCHESTRATOR EXECUTION REPORT                  ║
╚══════════════════════════════════════════════════════════╝

Task ID: {data['task_id']}
Timestamp: {data['timestamp']}

USER QUERY
──────────────────────────────────────────────────────────
{data['user_query']}

INTENT DETECTION
──────────────────────────────────────────────────────────
Intent: {data['intent']['name']}
Confidence: {data['intent']['confidence']:.2%}
Method: {data['intent']['detection_method']}

ROUTING
──────────────────────────────────────────────────────────
Selected Agent: {data['routing']['selected_agent']}
Agent URL: {data['routing']['agent_url']}
Was Fallback: {data['routing']['was_fallback']}
Routing Score: {data['routing']['routing_score']:.2f}

EXECUTION
──────────────────────────────────────────────────────────
Duration: {data['execution']['duration_ms']} ms
Success: {data['execution']['success']}

RESPONSE
──────────────────────────────────────────────────────────
{data['response']['content'][:500]}
{'...(truncated)' if len(data['response']['content']) > 500 else ''}

══════════════════════════════════════════════════════════
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content.strip())
        
        return filepath
    
    def _generate_markdown(self, task_id: str, data: Dict) -> Path:
        """Generate Markdown report"""
        filename = f"{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.output_dir / filename
        
        content = f"""# Orchestrator Execution Report

**Task ID:** `{data['task_id']}`  
**Timestamp:** {data['timestamp']}

---

## 📝 User Query

```
{data['user_query']}
```

---

## 🎯 Intent Detection

| Property | Value |
|----------|-------|
| **Intent** | {data['intent']['name']} |
| **Confidence** | {data['intent']['confidence']:.2%} |
| **Method** | {data['intent']['detection_method']} |

---

## 🔀 Routing

| Property | Value |
|----------|-------|
| **Selected Agent** | {data['routing']['selected_agent']} |
| **Agent URL** | {data['routing']['agent_url']} |
| **Was Fallback** | {data['routing']['was_fallback']} |
| **Routing Score** | {data['routing']['routing_score']:.2f} |

---

## ⚡ Execution

| Property | Value |
|----------|-------|
| **Duration** | {data['execution']['duration_ms']} ms |
| **Success** | {'✅' if data['execution']['success'] else '❌'} {data['execution']['success']} |
| **Start Time** | {data['execution'].get('start_time', 'N/A')} |
| **End Time** | {data['execution'].get('end_time', 'N/A')} |

---

## 💬 Response

```
{data['response']['content']}
```

---

## 📊 Metadata

```json
{json.dumps(data['metadata'], indent=2)}
```

---

*Generated by Orchestrator Report Generator*
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def generate_summary_report(self, tasks: List[Dict]) -> Dict[str, str]:
        """Generate summary report for multiple tasks"""
        summary_data = {
            'generated_at': datetime.now().isoformat(),
            'total_tasks': len(tasks),
            'successful': sum(1 for t in tasks if t.get('success', False)),
            'failed': sum(1 for t in tasks if not t.get('success', False)),
            'agents_used': {},
            'intents_detected': {},
            'avg_duration_ms': 0
        }
        
        # Calculate statistics
        total_duration = 0
        for task in tasks:
            # Agent usage
            agent = task.get('agent_used', 'unknown')
            summary_data['agents_used'][agent] = summary_data['agents_used'].get(agent, 0) + 1
            
            # Intent distribution
            intent = task.get('intent', 'unknown')
            summary_data['intents_detected'][intent] = summary_data['intents_detected'].get(intent, 0) + 1
            
            # Duration
            total_duration += task.get('duration_ms', 0)
        
        if tasks:
            summary_data['avg_duration_ms'] = total_duration / len(tasks)
        
        # Generate summary file
        filename = f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Generated summary report: {filepath}")
        
        return {'json': str(filepath), 'summary': summary_data}


# Singleton instance
_generator = None

def get_report_generator() -> ReportGenerator:
    """Get or create report generator singleton"""
    global _generator
    if _generator is None:
        _generator = ReportGenerator()
    return _generator

