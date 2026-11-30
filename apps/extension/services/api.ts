import {
  TaskResponse,
  PageContext,
  ActionResult,
  ApprovalResponse,
  InteractionMode,
  StoredConversation,
  GeneratedDocument,
} from '../types';
import { RecareWsClient } from './wsClient';
import { StorageService } from './storage';

let cachedApiUrl: string | null = null;

const getHeaders = async (extra?: Record<string, string>): Promise<Record<string, string>> => {
  let deviceId = 'unknown_client';
  try {
    deviceId = await StorageService.getDeviceId();
  } catch {}
  return {
    'Content-Type': 'application/json',
    'X-Device-Id': deviceId,
    'X-Tenant-Id': deviceId,
    ...(extra || {}),
  };
};

export const getApiBaseUrl = async (): Promise<string> => {
  if (cachedApiUrl) return cachedApiUrl;
  try {
    if (typeof chrome !== 'undefined' && chrome?.storage?.sync) {
      const data = await chrome.storage.sync.get('recare_api_url');
      if (data?.recare_api_url && typeof data.recare_api_url === 'string') {
        cachedApiUrl = data.recare_api_url.replace(/\/+$/, '');
        return cachedApiUrl;
      }
    }
  } catch {
    // Non-extension or test environment fallback
  }
  const envUrl = (import.meta as any).env?.VITE_RECARE_API_URL;
  const resolved = (envUrl || 'http://127.0.0.1:8000').replace(/\/+$/, '');
  cachedApiUrl = resolved;
  return resolved;
};

export const setApiBaseUrlOverride = async (url: string | null): Promise<void> => {
  cachedApiUrl = url ? url.replace(/\/+$/, '') : null;
  try {
    if (typeof chrome !== 'undefined' && chrome?.storage?.sync) {
      if (url) {
        await chrome.storage.sync.set({ recare_api_url: url.replace(/\/+$/, '') });
      } else {
        await chrome.storage.sync.remove('recare_api_url');
      }
    }
  } catch {
    // Ignore storage errors
  }
};

export class RecareApiClient {
  static async checkHealth(): Promise<boolean> {
    try {
      const baseUrl = await getApiBaseUrl();
      const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
      const timer = controller ? setTimeout(() => controller.abort(), 15000) : null;
      try {
        const res = await fetch(`${baseUrl}/health`, {
          signal: controller?.signal,
        });
        return res.ok;
      } finally {
        if (timer) clearTimeout(timer);
      }
    } catch {
      return false;
    }
  }

  static async listTasks(limit: number = 25): Promise<TaskResponse[]> {
    let remoteList: TaskResponse[] = [];
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await getHeaders();
      const res = await fetch(`${baseUrl}/api/v1/tasks?limit=${limit}`, { headers });
      if (res.ok) {
        remoteList = await res.json();
      }
    } catch {
      // Backend not reached or offline
    }

    // Merge with locally recorded tasks so all on-device and chat actions are always visible
    const localTasks = await StorageService.getTasks();
    const taskMap = new Map<string, TaskResponse>();

    // 1. Put remote tasks first
    for (const rt of remoteList) {
      taskMap.set(rt.task_id, rt);
    }

    // 2. Overlay / add local tasks
    for (const lt of localTasks) {
      const existing = taskMap.get(lt.task_id);
      if (existing) {
        // Merge tool calls
        const mergedCalls = [...(existing.tool_calls || [])];
        const existingCallIds = new Set(mergedCalls.map((c) => c.action_id));
        for (const tc of lt.tool_calls || []) {
          if (!existingCallIds.has(tc.id)) {
            mergedCalls.push({
              action_id: tc.id,
              tool_name: tc.tool_name,
              target: tc.target,
              parameters: tc.parameters,
              status: tc.status,
              result: tc.result,
              timestamp: tc.timestamp,
            });
          }
        }
        taskMap.set(lt.task_id, {
          ...existing,
          tool_calls: mergedCalls,
        });
      } else {
        taskMap.set(lt.task_id, {
          task_id: lt.task_id,
          state: lt.state as any,
          mode: lt.mode as any,
          user_request: lt.user_request,
          completion_summary: lt.completion_summary,
          error: lt.error,
          domain: lt.domain,
          createdAt: lt.createdAt,
          tool_calls: (lt.tool_calls || []).map((tc) => ({
            action_id: tc.id,
            tool_name: tc.tool_name,
            target: tc.target,
            parameters: tc.parameters,
            status: tc.status,
            result: tc.result,
            timestamp: tc.timestamp,
          })),
        });
      }
    }

    return Array.from(taskMap.values());
  }

  static async deleteTaskRemote(taskId: string): Promise<void> {
    await StorageService.deleteTask(taskId);
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await getHeaders();
      await fetch(`${baseUrl}/api/v1/tasks/${taskId}`, {
        method: 'DELETE',
        headers,
      });
    } catch {}
  }

  static async recordAction(data: {
    taskId?: string;
    userRequest?: string;
    mode?: string;
    toolName: string;
    target?: string;
    parameters?: Record<string, any>;
    status?: 'SUCCESS' | 'FAILED' | 'PENDING' | 'EXECUTING';
    result?: string;
    currentUrl?: string;
    currentDomain?: string;
    pageTitle?: string;
  }): Promise<void> {
    // 1. Immediately store in extension local storage
    await StorageService.recordToolCall({
      taskId: data.taskId,
      userRequest: data.userRequest,
      mode: data.mode,
      domain: data.currentDomain,
      url: data.currentUrl,
      toolName: data.toolName,
      target: data.target,
      parameters: data.parameters,
      status: data.status,
      result: data.result,
    });

    // 2. Fire-and-forget sync to backend database
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await getHeaders();
      await fetch(`${baseUrl}/api/v1/tasks/record-action`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          task_id: data.taskId,
          user_request: data.userRequest,
          mode: data.mode || 'assist',
          tool_name: data.toolName,
          target: data.target,
          parameters: data.parameters,
          status: data.status || 'SUCCESS',
          result: data.result,
          current_url: data.currentUrl,
          current_domain: data.currentDomain,
          page_title: data.pageTitle,
        }),
      });
    } catch {}
  }

  static async connectRealtime(): Promise<void> {
    await RecareWsClient.connect();
  }

  static async sendChat(
    message: string,
    pageContext?: PageContext,
    mode: InteractionMode = 'guide',
    simplified: boolean = false,
    conversationHistory: Array<{ role: string; content: string }> = [],
    onStatus?: (statusText: string) => void,
    imageBase64?: string
  ): Promise<{
    reply: string;
    spoken_summary?: string;
    highlight_targets: Array<{ element_id?: string; selector?: string; label?: string }>;
    suggested_actions: string[];
    suggested_task?: string;
    generated_document?: GeneratedDocument;
  }> {
    try {
      const wsRes = await RecareWsClient.sendRequest<any>(
        'chat',
        {
          message,
          page_context: pageContext,
          mode,
          simplified_language: simplified,
          conversation_history: conversationHistory,
          image_base64: imageBase64,
        },
        onStatus
      );
      if (wsRes) return wsRes;
    } catch {}

    const baseUrl = await getApiBaseUrl();
    const res = await fetch(`${baseUrl}/api/v1/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        page_context: pageContext,
        mode,
        simplified_language: simplified,
        conversation_history: conversationHistory,
        image_base64: imageBase64,
      }),
    });
    if (!res.ok) {
      throw new Error(`Chat error (${res.status}): ${await res.text()}`);
    }
    return res.json();
  }

  static async transcribeAudio(audioBase64: string, mimeType: string = 'audio/webm'): Promise<string> {
    try {
      const wsRes = await RecareWsClient.sendRequest<{ transcript?: string }>('transcribe', {
        audio_base64: audioBase64,
        mime_type: mimeType,
      });
      if (wsRes && typeof wsRes.transcript === 'string') {
        return wsRes.transcript.trim();
      }
    } catch {}

    const baseUrl = await getApiBaseUrl();
    const res = await fetch(`${baseUrl}/api/v1/chat/transcribe`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        audio_base64: audioBase64,
        mime_type: mimeType,
      }),
    });
    if (!res.ok) {
      throw new Error(`Transcribe error (${res.status})`);
    }
    const data = await res.json();
    return (data.transcript || '').trim();
  }

  static async createTask(
    userRequest: string,
    mode: InteractionMode,
    pageContext?: PageContext,
    onStatus?: (statusText: string) => void
  ): Promise<TaskResponse> {
    try {
      const wsRes = await RecareWsClient.sendRequest<TaskResponse>(
        'task_start',
        {
          user_request: userRequest,
          mode,
          page_context: pageContext,
        },
        onStatus
      );
      if (wsRes) return wsRes;
    } catch {}

    const baseUrl = await getApiBaseUrl();
    const headers = await getHeaders();
    const deviceId = await StorageService.getDeviceId();
    const res = await fetch(`${baseUrl}/api/v1/tasks`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        user_request: userRequest,
        mode,
        page_context: pageContext,
        tenant_id: deviceId,
      }),
    });
    if (!res.ok) {
      throw new Error(`Task creation error (${res.status}): ${await res.text()}`);
    }
    return res.json();
  }

  static async submitActionResult(
    taskId: string,
    actionResult: ActionResult,
    pageContext?: PageContext,
    onStatus?: (statusText: string) => void
  ): Promise<TaskResponse> {
    try {
      const wsRes = await RecareWsClient.sendRequest<TaskResponse>(
        'task_action_result',
        {
          task_id: taskId,
          action_result: actionResult,
          page_context: pageContext,
        },
        onStatus
      );
      if (wsRes) return wsRes;
    } catch {}

    const baseUrl = await getApiBaseUrl();
    const res = await fetch(`${baseUrl}/api/v1/tasks/${taskId}/action-result`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action_result: actionResult,
        page_context: pageContext,
      }),
    });
    if (!res.ok) {
      throw new Error(`Action result submission error (${res.status}): ${await res.text()}`);
    }
    return res.json();
  }

  static async submitApproval(
    taskId: string,
    approval: ApprovalResponse,
    pageContext?: PageContext
  ): Promise<TaskResponse> {
    try {
      const wsRes = await RecareWsClient.sendRequest<TaskResponse>('task_approval', {
        task_id: taskId,
        approval,
        page_context: pageContext,
      });
      if (wsRes) return wsRes;
    } catch {}

    const baseUrl = await getApiBaseUrl();
    const res = await fetch(`${baseUrl}/api/v1/tasks/${taskId}/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        approval,
        page_context: pageContext,
      }),
    });
    if (!res.ok) {
      throw new Error(`Approval error (${res.status}): ${await res.text()}`);
    }
    return res.json();
  }

  static async cancelTask(taskId: string): Promise<TaskResponse> {
    const baseUrl = await getApiBaseUrl();
    const res = await fetch(`${baseUrl}/api/v1/tasks/${taskId}/cancel`, {
      method: 'POST',
    });
    if (!res.ok) {
      throw new Error(`Task cancel error: ${await res.text()}`);
    }
    return res.json();
  }

  // ─── Conversation Sync (Server-side persistence with per-device isolation) ───

  private static async _deviceHeaders(): Promise<Record<string, string>> {
    const deviceId = await StorageService.getDeviceId();
    return { 'Content-Type': 'application/json', 'X-Device-Id': deviceId };
  }

  /** Fetch all conversations for this device from the server */
  static async fetchConversations(limit: number = 50): Promise<StoredConversation[]> {
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await this._deviceHeaders();
      const res = await fetch(`${baseUrl}/api/v1/conversations?limit=${limit}`, { headers });
      if (!res.ok) return [];
      return await res.json();
    } catch {
      return [];
    }
  }

  /** Sync (upsert) a full conversation to the server */
  static async syncConversation(conversation: StoredConversation): Promise<void> {
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await this._deviceHeaders();
      await fetch(`${baseUrl}/api/v1/conversations`, {
        method: 'PUT',
        headers,
        body: JSON.stringify(conversation),
      });
    } catch {
      // Silently fail — local storage is the primary write path
    }
  }

  /** Delete a conversation from the server */
  static async deleteConversationRemote(conversationId: string): Promise<void> {
    try {
      const baseUrl = await getApiBaseUrl();
      const headers = await this._deviceHeaders();
      await fetch(`${baseUrl}/api/v1/conversations/${conversationId}`, {
        method: 'DELETE',
        headers,
      });
    } catch {
      // Silently fail
    }
  }
}
