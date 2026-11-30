from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.schemas.actions import BrowserAction, ActionResult
from app.schemas.safety import ApprovalRequest
from app.schemas.page_context import PageContext

class TaskState(str, Enum):
    IDLE = "IDLE"
    UNDERSTANDING = "UNDERSTANDING"
    PLANNING = "PLANNING"
    WAITING_FOR_ACTION = "WAITING_FOR_ACTION"
    EXECUTING = "EXECUTING"
    WAITING_FOR_USER_APPROVAL = "WAITING_FOR_USER_APPROVAL"
    WAITING_FOR_USER_INPUT = "WAITING_FOR_USER_INPUT"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    PAUSED = "PAUSED"

class PlanStep(BaseModel):
    step_number: int = Field(..., description="Sequential step index")
    description: str = Field(..., description="Human-readable step description")
    action_type: Optional[str] = Field(None, description="Action type if mapped to a browser action")
    status: str = Field("PENDING", description="PENDING, IN_PROGRESS, COMPLETED, FAILED, SKIPPED")
    risk_level: str = Field("LOW", description="LOW, MEDIUM, HIGH")

class TaskCreate(BaseModel):
    user_request: str = Field(..., min_length=1, description="Natural language goal or question")
    mode: str = Field("assist", description="Interaction mode: guide, assist, autonomous")
    page_context: Optional[PageContext] = Field(None, description="Initial active page context")
    tenant_id: Optional[str] = Field(None, description="Stable device or user tenant ID for multi-tenant isolation")

class ToolCallRecord(BaseModel):
    action_id: str = Field(..., description="Action UUID")
    tool_name: str = Field(..., description="CLICK, FILL, SCROLL, NAVIGATE, SEARCH, HIGHLIGHT, RESEARCH, etc.")
    target: Optional[str] = Field(None, description="Accessible control name or CSS selector")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Tool parameters e.g. text value, deltaY, submit")
    status: str = Field("SUCCESS", description="SUCCESS, FAILED, PENDING, EXECUTING")
    result: Optional[str] = Field(None, description="Observation or error message")
    timestamp: Optional[str] = Field(None, description="ISO timestamp")

class RecordActionRequest(BaseModel):
    task_id: Optional[str] = Field(None, description="Existing task ID or generate new")
    user_request: Optional[str] = Field(None, description="Description of the user prompt or action")
    mode: Optional[str] = Field("assist", description="Interaction mode")
    tool_name: str = Field(..., description="Action/tool type e.g. CLICK, FILL, SCROLL, NAVIGATE, HIGHLIGHT")
    target: Optional[str] = Field(None, description="Target label or description")
    parameters: Optional[Dict[str, Any]] = Field(None, description="Payload/value/deltaY")
    status: str = Field("SUCCESS", description="SUCCESS or FAILED")
    result: Optional[str] = Field(None, description="Observation or status note")
    current_url: Optional[str] = Field(None, description="Active page URL")
    current_domain: Optional[str] = Field(None, description="Active page domain")
    page_title: Optional[str] = Field(None, description="Active page title")

class TaskResponse(BaseModel):
    task_id: str = Field(..., description="Unique task identifier")
    tenant_id: Optional[str] = Field(None, description="Stable device or user tenant ID")
    state: TaskState = Field(..., description="Current state machine status")
    mode: str = Field(..., description="Active interaction mode")
    user_request: str = Field(..., description="Original user request")
    plan: Optional[List[PlanStep]] = Field(None, description="Structured execution plan steps")
    current_action: Optional[BrowserAction] = Field(None, description="Pending action for extension to execute")
    pending_approval: Optional[ApprovalRequest] = Field(None, description="Required approval prompt if blocked")
    message: Optional[str] = Field(None, description="Agent explanation or status update message for the user")
    completion_summary: Optional[str] = Field(None, description="Summary when task completes")
    error: Optional[str] = Field(None, description="Error explanation if task failed")
    generated_document: Optional[Dict[str, Any]] = Field(None, description="Synthesized research report or document file")
    tool_calls: List[ToolCallRecord] = Field(default_factory=list, description="Historical tool calls executed in this task")
