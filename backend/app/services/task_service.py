from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete, or_
from sqlalchemy.orm import selectinload
from app.models.task import TaskModel, ActionStepModel, ApprovalRecordModel
from app.schemas.task import TaskCreate, TaskResponse, TaskState, ToolCallRecord, RecordActionRequest
from app.schemas.actions import ActionResult
from app.schemas.safety import ApprovalResponse
from app.agent.orchestrator import RecareAgentOrchestrator
from app.core.logging import logger

orchestrator = RecareAgentOrchestrator()

def _step_to_tool_call(step: ActionStepModel) -> ToolCallRecord:
    res_str = None
    if isinstance(step.result, dict):
        res_str = str(step.result.get("error") or step.result.get("result") or step.result.get("observed_changes") or "")
    elif step.result:
        res_str = str(step.result)
    return ToolCallRecord(
        action_id=step.id,
        tool_name=step.action_type,
        target=step.description or step.target_selector or step.target_element_id or "Webpage control",
        parameters=step.action_payload,
        status=step.status,
        result=res_str or None,
        timestamp=step.created_at.isoformat() if step.created_at else None,
    )

class TaskService:
    @staticmethod
    async def create_task(db: AsyncSession, payload: TaskCreate) -> TaskResponse:
        task_id = str(uuid.uuid4())
        page_dict = payload.page_context.model_dump() if payload.page_context else {}
        
        # Run through orchestrator for initial plan and possible action
        response = await orchestrator.step_task(
            task_id=task_id,
            user_request=payload.user_request,
            mode=payload.mode,
            page_context=page_dict,
        )

        task_record = TaskModel(
            id=task_id,
            tenant_id=payload.tenant_id,
            user_request=payload.user_request,
            state=response.state.value,
            mode=payload.mode,
            current_url=page_dict.get("url"),
            current_domain=page_dict.get("domain"),
            page_title=page_dict.get("title"),
            plan=[p.model_dump() for p in (response.plan or [])],
            completion_summary=response.completion_summary,
            error_message=response.error,
        )
        db.add(task_record)

        # Record initial tool call step if one was resolved
        if response.current_action:
            target_str = (
                response.current_action.target.accessible_name
                or response.current_action.target.selector
                or response.current_action.reason
                if response.current_action.target
                else response.current_action.reason
            ) or "Target control"
            step_record = ActionStepModel(
                id=response.current_action.action_id,
                task_id=task_id,
                step_number=1,
                action_type=response.current_action.type.value,
                description=response.current_action.reason or target_str,
                target_selector=response.current_action.target.selector if response.current_action.target else None,
                target_element_id=response.current_action.target.element_id if response.current_action.target else None,
                action_payload={"value": response.current_action.value, "options": response.current_action.options},
                status="PENDING",
                risk_level=response.current_action.risk_level,
            )
            db.add(step_record)
            response.tool_calls.append(
                ToolCallRecord(
                    action_id=response.current_action.action_id,
                    tool_name=response.current_action.type.value,
                    target=target_str,
                    parameters={"value": response.current_action.value, "options": response.current_action.options},
                    status="PENDING",
                    result=None,
                    timestamp=datetime.now(timezone.utc).isoformat(),
                )
            )

        await db.commit()
        return response

    @staticmethod
    async def list_tasks(
        db: AsyncSession, limit: int = 25, offset: int = 0, tenant_id: Optional[str] = None
    ) -> List[TaskResponse]:
        query = select(TaskModel).options(selectinload(TaskModel.action_steps))
        if tenant_id:
            query = query.where(or_(TaskModel.tenant_id == tenant_id, TaskModel.tenant_id.is_(None)))
        result = await db.execute(
            query.order_by(TaskModel.created_at.desc()).limit(limit).offset(offset)
        )
        tasks = result.scalars().all()
        return [
            TaskResponse(
                task_id=t.id,
                tenant_id=t.tenant_id,
                state=TaskState(t.state),
                mode=t.mode,
                user_request=t.user_request,
                plan=t.plan,
                completion_summary=t.completion_summary,
                error=t.error_message,
                tool_calls=[_step_to_tool_call(s) for s in (t.action_steps or [])],
            )
            for t in tasks
        ]

    @staticmethod
    async def get_task(
        db: AsyncSession, task_id: str, tenant_id: Optional[str] = None
    ) -> Optional[TaskResponse]:
        query = select(TaskModel).options(selectinload(TaskModel.action_steps)).where(TaskModel.id == task_id)
        if tenant_id:
            query = query.where(or_(TaskModel.tenant_id == tenant_id, TaskModel.tenant_id.is_(None)))
        result = await db.execute(query)
        task = result.scalar_one_or_none()
        if not task:
            return None
            
        return TaskResponse(
            task_id=task.id,
            tenant_id=task.tenant_id,
            state=TaskState(task.state),
            mode=task.mode,
            user_request=task.user_request,
            plan=task.plan,
            completion_summary=task.completion_summary,
            error=task.error_message,
            tool_calls=[_step_to_tool_call(s) for s in (task.action_steps or [])],
        )

    @staticmethod
    async def delete_task(db: AsyncSession, task_id: str, tenant_id: Optional[str] = None) -> bool:
        query = select(TaskModel).where(TaskModel.id == task_id)
        if tenant_id:
            query = query.where(or_(TaskModel.tenant_id == tenant_id, TaskModel.tenant_id.is_(None)))
        result = await db.execute(query)
        task = result.scalar_one_or_none()
        if not task:
            return False
        await db.delete(task)
        await db.commit()
        return True

    @staticmethod
    async def cancel_task(db: AsyncSession, task_id: str) -> Optional[TaskResponse]:
        result = await db.execute(select(TaskModel).where(TaskModel.id == task_id))
        task = result.scalar_one_or_none()
        if not task:
            return None
            
        task.state = TaskState.CANCELLED.value
        task.is_active = False
        await db.commit()
        
        return TaskResponse(
            task_id=task.id,
            state=TaskState.CANCELLED,
            mode=task.mode,
            user_request=task.user_request,
            plan=task.plan,
            message="Task was stopped by user.",
        )

    @staticmethod
    async def resume_task(db: AsyncSession, task_id: str, page_context: Optional[Dict[str, Any]] = None) -> Optional[TaskResponse]:
        result = await db.execute(select(TaskModel).where(TaskModel.id == task_id))
        task = result.scalar_one_or_none()
        if not task:
            return None
            
        response = await orchestrator.step_task(
            task_id=task.id,
            user_request=task.user_request,
            mode=task.mode,
            page_context=page_context,
        )
        
        task.state = response.state.value
        if response.plan:
            task.plan = [p.model_dump() for p in response.plan]
        await db.commit()
        return response

    @staticmethod
    async def handle_approval(db: AsyncSession, task_id: str, approval: ApprovalResponse, page_context: Optional[Dict[str, Any]] = None) -> Optional[TaskResponse]:
        result = await db.execute(select(TaskModel).where(TaskModel.id == task_id))
        task = result.scalar_one_or_none()
        if not task:
            return None
            
        response = await orchestrator.step_task(
            task_id=task.id,
            user_request=task.user_request,
            mode=task.mode,
            page_context=page_context,
            approved=approval.approved,
        )
        
        task.state = response.state.value
        await db.commit()
        return response

    @staticmethod
    async def submit_action_result(db: AsyncSession, task_id: str, action_result: ActionResult, page_context: Optional[Dict[str, Any]] = None) -> Optional[TaskResponse]:
        result = await db.execute(select(TaskModel).where(TaskModel.id == task_id))
        task = result.scalar_one_or_none()
        if not task:
            return None
            
        response = await orchestrator.step_task(
            task_id=task.id,
            user_request=task.user_request,
            mode=task.mode,
            page_context=page_context,
            last_action_result=action_result,
        )
        
        task.state = response.state.value
        task.completion_summary = response.completion_summary
        task.error_message = response.error

        # Update status and observation of the executed action step
        step_res = await db.execute(
            select(ActionStepModel).where(
                ActionStepModel.task_id == task_id,
                ActionStepModel.id == action_result.action_id,
            )
        )
        step = step_res.scalar_one_or_none()
        if step:
            step.status = "SUCCESS" if action_result.success else "FAILED"
            step.result = {
                "success": action_result.success,
                "error": action_result.error,
                "current_url": action_result.current_url,
                "observed_changes": action_result.observed_changes,
            }

        # If orchestrator determined a subsequent action step, record it
        if response.current_action:
            count_res = await db.execute(
                select(func.count(ActionStepModel.id)).where(ActionStepModel.task_id == task_id)
            )
            step_num = (count_res.scalar() or 0) + 1
            target_str = (
                response.current_action.target.accessible_name
                or response.current_action.target.selector
                or response.current_action.reason
                if response.current_action.target
                else response.current_action.reason
            ) or f"Step {step_num} control"
            next_step = ActionStepModel(
                id=response.current_action.action_id,
                task_id=task_id,
                step_number=step_num,
                action_type=response.current_action.type.value,
                description=response.current_action.reason or target_str,
                target_selector=response.current_action.target.selector if response.current_action.target else None,
                target_element_id=response.current_action.target.element_id if response.current_action.target else None,
                action_payload={"value": response.current_action.value, "options": response.current_action.options},
                status="PENDING",
                risk_level=response.current_action.risk_level,
            )
            db.add(next_step)

        await db.commit()

        # Load all updated tool calls onto the returned response
        steps_res = await db.execute(
            select(ActionStepModel).where(ActionStepModel.task_id == task_id).order_by(ActionStepModel.step_number)
        )
        response.tool_calls = [_step_to_tool_call(s) for s in steps_res.scalars().all()]
        return response

    @staticmethod
    async def record_action(
        db: AsyncSession, payload: RecordActionRequest, tenant_id: Optional[str] = None
    ) -> TaskResponse:
        """Record an executed tool call or browser action into task history."""
        task_id = payload.task_id or str(uuid.uuid4())
        task_res = await db.execute(select(TaskModel).where(TaskModel.id == task_id))
        task = task_res.scalar_one_or_none()

        action_summary = payload.result or f"Executed {payload.tool_name} on {payload.target or 'webpage'}"
        if not task:
            task = TaskModel(
                id=task_id,
                tenant_id=tenant_id,
                user_request=payload.user_request or f"Action: {payload.tool_name}",
                state="COMPLETED" if payload.status == "SUCCESS" else "FAILED",
                mode=payload.mode or "assist",
                current_url=payload.current_url,
                current_domain=payload.current_domain,
                page_title=payload.page_title,
                completion_summary=action_summary,
            )
            db.add(task)
        else:
            task.completion_summary = action_summary
            if tenant_id and not task.tenant_id:
                task.tenant_id = tenant_id
            if payload.status == "FAILED":
                task.state = "FAILED"

        count_res = await db.execute(
            select(func.count(ActionStepModel.id)).where(ActionStepModel.task_id == task_id)
        )
        step_num = (count_res.scalar() or 0) + 1

        step = ActionStepModel(
            id=str(uuid.uuid4()),
            task_id=task_id,
            step_number=step_num,
            action_type=payload.tool_name,
            description=payload.target or payload.user_request or f"{payload.tool_name} action",
            action_payload=payload.parameters,
            status=payload.status,
            result={"result": payload.result},
        )
        db.add(step)
        await db.commit()

        return await TaskService.get_task(db, task_id, tenant_id) or TaskResponse(
            task_id=task_id,
            tenant_id=tenant_id,
            state=TaskState.COMPLETED,
            mode=payload.mode or "assist",
            user_request=task.user_request,
            completion_summary=action_summary,
            tool_calls=[_step_to_tool_call(step)],
        )
