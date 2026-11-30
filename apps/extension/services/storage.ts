import { UserPreferences, StoredConversation } from '../types';

const PREFERENCES_STORAGE_KEY = 'recare_user_preferences';
const ONBOARDING_COMPLETED_KEY = 'recare_onboarding_completed';
const CONVERSATIONS_STORAGE_KEY = 'recare_conversations';
const ACTIVE_CONVERSATION_KEY = 'recare_active_conversation_id';
const TASKS_STORAGE_KEY = 'recare_tasks';
const DEVICE_ID_KEY = 'recare_device_id';
const MAX_STORED_CONVERSATIONS = 40;
const MAX_STORED_TASKS = 50;

export interface StoredToolCall {
  id: string;
  tool_name: string;
  target?: string;
  parameters?: Record<string, any>;
  status: 'SUCCESS' | 'FAILED' | 'PENDING' | 'EXECUTING';
  result?: string;
  timestamp: string;
}

export interface StoredTask {
  task_id: string;
  user_request: string;
  mode: string;
  state: string;
  domain?: string;
  url?: string;
  createdAt: string;
  updatedAt: string;
  completion_summary?: string;
  error?: string;
  tool_calls: StoredToolCall[];
}

export const DEFAULT_PREFERENCES: UserPreferences = {
  interaction_mode: 'assist',
  inference_mode: 'PREFER_IN_CLOUD',
  speech_rate: 1.0,
  text_size: 'medium',
  voice_enabled: true,
  response_output_mode: 'both',
  voice_gender: 'neutral',
  simplified_language: false,
  reduced_motion: false,
  high_contrast: false,
  auto_approve_low_risk: true,
  require_action_approval: false,
};

async function readStorage<T>(key: string): Promise<T | null> {
  try {
    if (typeof chrome !== 'undefined' && chrome.storage?.local) {
      const result = await chrome.storage.local.get(key);
      return (result[key] as T) ?? null;
    }
    if (typeof localStorage !== 'undefined') {
      const raw = localStorage.getItem(key);
      return raw ? (JSON.parse(raw) as T) : null;
    }
  } catch {
    // Ignore storage read errors in restricted test contexts
  }
  return null;
}

async function writeStorage<T>(key: string, value: T): Promise<void> {
  try {
    if (typeof chrome !== 'undefined' && chrome.storage?.local) {
      await chrome.storage.local.set({ [key]: value });
    } else if (typeof localStorage !== 'undefined') {
      localStorage.setItem(key, JSON.stringify(value));
    }
  } catch (e) {
    console.warn(`Failed to write ${key} to storage:`, e);
  }
}

export class StorageService {
  /**
   * Returns a stable per-installation device ID.
   * Generated on first run and persisted in extension storage.
   * Used as X-Device-Id header for per-user conversation isolation on the server.
   */
  static async getDeviceId(): Promise<string> {
    const existing = await readStorage<string>(DEVICE_ID_KEY);
    if (existing) return existing;
    const newId = `dev_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`;
    await writeStorage(DEVICE_ID_KEY, newId);
    return newId;
  }

  static async getPreferences(): Promise<UserPreferences> {
    const stored = await readStorage<UserPreferences>(PREFERENCES_STORAGE_KEY);
    return stored ? { ...DEFAULT_PREFERENCES, ...stored } : DEFAULT_PREFERENCES;
  }

  static async savePreferences(prefs: Partial<UserPreferences>): Promise<UserPreferences> {
    const current = await this.getPreferences();
    const updated = { ...current, ...prefs };
    await writeStorage(PREFERENCES_STORAGE_KEY, updated);
    return updated;
  }

  static async isOnboardingCompleted(): Promise<boolean> {
    const stored = await readStorage<boolean | string>(ONBOARDING_COMPLETED_KEY);
    return stored === true || stored === 'true';
  }

  static async setOnboardingCompleted(completed: boolean = true): Promise<void> {
    await writeStorage(ONBOARDING_COMPLETED_KEY, completed);
  }

  /** Retrieve all saved conversation threads sorted newest-first (local cache) */
  static async getConversations(): Promise<StoredConversation[]> {
    const stored = await readStorage<StoredConversation[]>(CONVERSATIONS_STORAGE_KEY);
    if (!Array.isArray(stored)) return [];
    return [...stored].sort(
      (a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime()
    );
  }

  /** Insert or update a conversation thread and persist locally */
  static async saveConversation(conversation: StoredConversation): Promise<StoredConversation[]> {
    const existing = await this.getConversations();
    const filtered = existing.filter((c) => c.id !== conversation.id);
    const next = [conversation, ...filtered].slice(0, MAX_STORED_CONVERSATIONS);
    await writeStorage(CONVERSATIONS_STORAGE_KEY, next);
    return next;
  }

  /** Remove a conversation thread from local storage */
  static async deleteConversation(conversationId: string): Promise<StoredConversation[]> {
    const existing = await this.getConversations();
    const next = existing.filter((c) => c.id !== conversationId);
    await writeStorage(CONVERSATIONS_STORAGE_KEY, next);
    const activeId = await this.getActiveConversationId();
    if (activeId === conversationId) {
      await this.setActiveConversationId(null);
    }
    return next;
  }

  static async getActiveConversationId(): Promise<string | null> {
    return await readStorage<string>(ACTIVE_CONVERSATION_KEY);
  }

  static async setActiveConversationId(conversationId: string | null): Promise<void> {
    await writeStorage(ACTIVE_CONVERSATION_KEY, conversationId);
  }

  // ─── Task History & Tool Call Persistence ───

  /** Retrieve all saved tasks sorted newest-first */
  static async getTasks(): Promise<StoredTask[]> {
    const stored = await readStorage<StoredTask[]>(TASKS_STORAGE_KEY);
    if (!Array.isArray(stored)) return [];
    return [...stored].sort(
      (a, b) =>
        new Date(b.updatedAt || b.createdAt).getTime() -
        new Date(a.updatedAt || a.createdAt).getTime()
    );
  }

  /** Insert or update a task thread */
  static async saveTask(task: StoredTask): Promise<StoredTask[]> {
    const existing = await this.getTasks();
    const filtered = existing.filter((t) => t.task_id !== task.task_id);
    const next = [task, ...filtered].slice(0, MAX_STORED_TASKS);
    await writeStorage(TASKS_STORAGE_KEY, next);
    return next;
  }

  /** Remove a task from local history */
  static async deleteTask(taskId: string): Promise<StoredTask[]> {
    const existing = await this.getTasks();
    const next = existing.filter((t) => t.task_id !== taskId);
    await writeStorage(TASKS_STORAGE_KEY, next);
    return next;
  }

  /** Record any tool call or browser action performed anywhere in the app */
  static async recordToolCall(data: {
    taskId?: string;
    userRequest?: string;
    mode?: string;
    domain?: string;
    url?: string;
    toolName: string;
    target?: string;
    parameters?: Record<string, any>;
    status?: 'SUCCESS' | 'FAILED' | 'PENDING' | 'EXECUTING';
    result?: string;
  }): Promise<StoredTask> {
    const existingTasks = await this.getTasks();
    const now = new Date().toISOString();

    // Attach to existing task if recent (within 45s) or matching ID
    const targetTaskId =
      data.taskId ||
      (existingTasks.length > 0 &&
      Date.now() - new Date(existingTasks[0].updatedAt || existingTasks[0].createdAt).getTime() < 45000
        ? existingTasks[0].task_id
        : `task_${Date.now()}`);

    let currentTask = existingTasks.find((t) => t.task_id === targetTaskId);
    const newToolCall: StoredToolCall = {
      id: `tc_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
      tool_name: data.toolName,
      target: data.target,
      parameters: data.parameters,
      status: data.status || 'SUCCESS',
      result: data.result,
      timestamp: now,
    };

    if (currentTask) {
      currentTask.updatedAt = now;
      currentTask.state = data.status === 'FAILED' ? 'FAILED' : 'COMPLETED';
      currentTask.tool_calls = [...(currentTask.tool_calls || []), newToolCall];
      if (data.result) currentTask.completion_summary = data.result;
    } else {
      currentTask = {
        task_id: targetTaskId,
        user_request: data.userRequest || `Action: ${data.toolName}`,
        mode: data.mode || 'assist',
        state: data.status === 'FAILED' ? 'FAILED' : 'COMPLETED',
        domain: data.domain,
        url: data.url,
        createdAt: now,
        updatedAt: now,
        completion_summary: data.result || `Executed ${data.toolName} tool`,
        tool_calls: [newToolCall],
      };
    }

    await this.saveTask(currentTask);
    return currentTask;
  }
}
