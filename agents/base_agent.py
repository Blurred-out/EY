from abc import ABC, abstractmethod
from typing import Dict, Any, List
from dataclasses import dataclass, asdict
from datetime import datetime
import json

@dataclass
class AgentResponse:
    """Standard response format for all agents"""
    agent_name: str
    status: str  # "success", "error", "partial"
    data: Dict[str, Any]
    errors: List[str] = None
    timestamp: str = None
    execution_time_ms: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
        if self.errors is None:
            self.errors = []
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)
    
    def format_metrics(self) -> Dict[str, Any]:
        """Return metrics for reporting"""
        return {
            "agent": self.agent_name,
            "status": self.status,
            "execution_time_ms": self.execution_time_ms,
            "timestamp": self.timestamp,
            "errors": self.errors if self.errors else []
        }

class BaseAgent(ABC):
    """Base class for all specialized agents"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.execution_time = 0
    
    @abstractmethod
    def execute(self, **kwargs) -> AgentResponse:
        """Execute agent-specific logic"""
        pass
    
    def _create_response(self, 
                        status: str, 
                        data: Dict[str, Any], 
                        errors: List[str] = None,
                        execution_time_ms: float = None) -> AgentResponse:
        """Helper to create standardized response"""
        return AgentResponse(
            agent_name=self.name,
            status=status,
            data=data,
            errors=errors or [],
            execution_time_ms=execution_time_ms
        )
    
    def get_description(self) -> str:
        """Return agent description"""
        return self.description