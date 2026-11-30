# Recare — AI Browser Agent & Accessibility Assistant
*(Built for Google #BuildHybridAI 2026 Hackathon)*

> **Core Principle:** *Software should adapt to people, not require people to adapt to software.*

> 🚀 **Quick Start for Judges & Users (Install in 1 Minute)**: For fast installation and testing instructions without building from source, read [**INSTRUCTIONS.md**](INSTRUCTIONS.md) or download [`recare-chrome-extension.zip`](https://github.com/AIApostle/recare/releases/latest).

Recare is an AI browser agent and accessibility assistant designed for Chrome and Chromium-based browsers. It helps users understand webpages, navigate unfamiliar software, and complete multi-step tasks using natural language, voice commands, and controlled browser execution.

Recare is powered by a **Hybrid AI Architecture**: combining on-device **Gemini Nano 4** in Chrome for private, low-latency page understanding and cloud **Gemini** models via **Firebase AI Logic** (`firebase/ai`) and **Firebase App Check** for complex task planning and browser tool execution.

---

## What Recare is About

Recare is an autonomous, multimodal AI browser assistant designed to ensure that **software adapts to people, not the other way around**. Built for Chrome and Chromium-based browsers, Recare acts as a personal digital navigator that understands webpages in real time, translates confusing jargon into plain language, explains complex user interfaces, and autonomously executes multi-step workflows (like filling forms, searching, and navigating menus) with human-in-the-loop safety.

Recare is powered by a **Hybrid AI Architecture**:
* **On-Device (Edge Privacy)**: Leverages **Gemini Nano 4** built into Google Chrome for instant, private page summaries, visual highlighting, and single-turn assistance without transmitting page contents to the cloud.
* **Cloud Reasoning (Firebase AI Logic)**: Employs **Gemini 2.5 / 3.5** models via **Firebase AI Logic** (`@firebase/ai`) and **Render backend** for deep planning, multi-step browser orchestration, and internet research.

---

## Who Recare is For

Recare was built with inclusive design at its foundation:

* **Users with Motor & Mobility Impairments**: Navigate complex websites, click hard-to-reach buttons, and fill tedious forms using simple voice commands, conversational requests, or keyboard shortcuts (`Ctrl+Shift+U`).
* **Visually Impaired & Low-Vision Users**: High-contrast visual element highlights, variable text scaling (Small to XL), smooth voice readouts with adjustable speech rates (0.5x to 2.0x), and screen structure extraction.
* **Cognitive & Neurodivergent Users**: Simplified language mode breaks down convoluted interfaces into plain, calm, step-by-step guidance without digital clutter.
* **Elderly & Casual Web Navigators**: Overcomes confusing modern websites, unexpected popups, and nested menus by letting users simply say what they want to accomplish.
* **Power Users & Researchers**: Hands-free web search, automated research summaries, and seamless form assistance.

---

## How Recare Reads Your Browser Screen

A frequent question is: *Can Recare read my browser screen, and how does it protect my privacy?*

Recare utilizes a hybrid visual and semantic screen-reading architecture:

1. **Semantic DOM Tree Extraction (`DomExtractor`)**:
   - Scans the active page for interactive controls (`button`, `a`, `input`, `select`, `textarea`, `[role="button"]`, `[role="tab"]`, etc.).
   - Computes computed accessible names using ARIA specifications (`aria-label`, `aria-labelledby`, `<label for="...">`, placeholders, and visible text).
   - Extracts page structure and reading hierarchy from headings (`h1` through `h6`).
2. **Privacy-Preserving Data Sanitization**:
   - **Password Fields**: Any input with `type="password"` is strictly sanitized to `[PASSWORD_PROTECTED]`. Passwords and sensitive credentials are never read, stored, or sent over any network.
   - **Form Scrubbing**: Credit card numbers and private inputs are filtered before any LLM inference.
   - **Zero Keystroke Logging**: Recare does not record background keystrokes.
3. **Multimodal Visual Grounding (Vision Screenshots)**:
   - When vision mode is enabled, the extension captures a secure, temporary base64 screenshot of the active viewport via `chrome.tabs.captureVisibleTab`.
   - This visual representation is passed to Gemini's multimodal vision model, allowing Recare to understand layouts, diagrams, charts, and visual icons that lack explicit text labels.
4. **Smart Auto-Dismiss Visual Highlighting (`DomHighlighter`)**:
   - When recommending or interacting with controls, Recare displays a high-visibility green border with an accessible label badge over the element.
   - **Auto-Dismiss Timer**: To prevent screen obstruction, highlights automatically fade out and disappear after **20 seconds**, or immediately if you click or type anywhere on the page.

---

## Key Features

- **Hybrid AI Logic (Google #BuildHybridAI)**:
  - **On-Device Inference**: Uses Gemini Nano 4 via `InferenceMode.PREFER_ON_DEVICE` for private, single-turn page explanations, content simplification, and summarization without sending page DOM to the cloud.
  - **Cloud Reasoning & Fallback**: Automatically routes multi-turn chat, complex workflow planning, and browser tool execution to cloud Gemini models.
  - **Firebase App Check**: Secures AI Logic endpoints against unauthorized use.
  - **Live Inference Indicators**: Visually signals whether a response ran `⚡ On-device (Nano 4)` or in the `☁️ Cloud`.
- **Webpage Understanding**: Scans active DOM elements, accessible roles, ARIA names, and page structure while preserving privacy (passwords are automatically sanitized and never collected).
- **Interactive Guidance**: Explains complex interfaces, translates technical terminology into plain language, and visually highlights controls on the page.
- **Controlled Browser Execution**: Performs clicks, form filling, search queries, navigation, and multi-step workflows through a strict, sandboxed execution engine.
- **Safety Policy & Action Approval Gating**: Consequential operations (such as making payments, submitting orders, deleting data, or navigating away) prompt an interactive confirmation modal. Users can toggle **"Require Approval for Actions"** in settings to require approval for all browser actions.
- **Multimodal & Live Audio Inputs**:
  - **Image & File Attachments**: Users can attach images, screenshots, or documents via the `+` button in the composer for multimodal AI analysis.
  - **Live Audio & Voice Recording**: Full push-to-talk voice recording using web `MediaRecorder` with backend audio transcription.
- **Web Search & Online Research**: Autonomous background research using DuckDuckGo and Wikipedia to answer questions about companies, unfamiliar websites, or search topics.
- **Accessibility (WCAG 2.2 AA)**:
  - **Voice Interaction**: Built-in Speech-to-Text and Text-to-Speech support with adjustable voice speed and voice selection.
  - **Keyboard Navigation**: Global shortcut (`Ctrl+Shift+U`) and visible focus indicators throughout the UI.
  - **Customizable Preferences**: Text resizing (Small to Extra Large), speech rate adjustments (0.5x to 2.0x), simplified language, high contrast, reduced motion, and action approval toggles.
- **Interaction Modes**:
  - **Guide**: Explains and highlights without executing actions.
  - **Assist**: Plans and executes approved actions in partnership with the user.
  - **Autonomous**: Completes authorized multi-step tasks while strictly respecting safety gates.

---

## Firebase AI Logic & Hybrid AI Architecture

Recare was architected specifically for Google's **#BuildHybridAI** challenge to bridge on-device edge privacy with cloud AI reasoning using the official `@firebase/ai` SDK.

### Where Firebase AI Logic is Implemented:

The entire client-side AI orchestration layer is implemented inside [`apps/extension/services/firebase-ai/`](apps/extension/services/firebase-ai/):

* **Core AI Service ([`apps/extension/services/firebase-ai/firebaseAiService.ts`](apps/extension/services/firebase-ai/firebaseAiService.ts))**:
  - Initializes Firebase AI using `getAI(app, { backend: new GoogleAIBackend() })`.
  - Configures multi-tier hybrid inference via `InferenceMode`:
    - `InferenceMode.PREFER_IN_CLOUD`: Prioritizes Gemini cloud models while automatically falling back to Chrome's local Gemini Nano if offline or network throttled.
    - `InferenceMode.PREFER_ON_DEVICE`: Prioritizes Chrome's built-in Gemini Nano for maximum privacy, falling back to cloud models when complex planning or multimodal vision is required.
    - `InferenceMode.ONLY_ON_DEVICE`: Strict privacy mode that guarantees zero DOM or user text is sent outside the browser.
  - Declares native function-calling tool schemas (`RECARE_BROWSER_TOOLS`) for browser actions:
    - `inspect_page`: Gathers active tab headings, interactive controls, and viewport state.
    - `highlight_element`: Triggers visual high-contrast bounding boxes with 20-second auto-dismissal.
    - `click_element`: Interacts with buttons, links, tabs, and toggles.
    - `fill_input`: Enters sanitized text into input fields and textareas.
    - `navigate_page`: Navigates to URLs, searches Google, or triggers browser history navigation (`__BACK__`, `__FORWARD__`, `__RELOAD__`, `__HOME__`, `__NEW_TAB__`).
    - `scroll_page`: Scrolls the viewport up or down by pixel deltas.
* **Firebase Client Config ([`apps/extension/services/firebase-ai/firebaseConfig.ts`](apps/extension/services/firebase-ai/firebaseConfig.ts))**:
  - Centralizes project credentials (`apiKey`, `projectId`, `authDomain`, `appId`, `appCheckDebugToken`).
  - Seamlessly pulls from Vite environment variables (`import.meta.env`) with built-in production fallbacks.
* **On-Device Detection ([`apps/extension/services/firebase-ai/nanoDetector.ts`](apps/extension/services/firebase-ai/nanoDetector.ts))**:
  - Probes Chrome's built-in AI runtime across W3C standard `LanguageModel` and `window.ai.languageModel`.
  - Tracks real-time availability states (`readily`, `downloadable`, `downloading`, `unsupported`).
* **Firebase App Check ([`apps/extension/services/firebase-ai/appCheck.ts`](apps/extension/services/firebase-ai/appCheck.ts))**:
  - Integrates Firebase App Check with custom debug attestation tokens to protect cloud Gemini endpoints against unauthorized abuse or automated scraping.

---

### 📦 Pre-Built Extension ZIP & Key Technology Links

For immediate testing, download or load the pre-built, production-ready extension directly:

* **Direct Download Extension ZIP**: [`release/recare-chrome-extension.zip`](release/recare-chrome-extension.zip)
* **Release Folder**: [`release/`](release/)
* **Live Hosted Test Bench**: [https://userecare.vercel.app](https://userecare.vercel.app) *(Demo controls: [`navigation.html`](apps/web/public/navigation.html))*

#### Key Technology Implementation Files

| Component / Technology | File Location & Link | Purpose |
| :--- | :--- | :--- |
| **Firebase AI Logic (`@firebase/ai`)** | [`apps/extension/services/firebase-ai/`](apps/extension/services/firebase-ai/) | Client-side hybrid AI initialization, routing & tool calling |
| **Firebase App Check** | [`appCheck.ts`](apps/extension/services/firebase-ai/appCheck.ts) | Attestation & API endpoint security |
| **On-Device Gemini Nano Detector** | [`nanoDetector.ts`](apps/extension/services/firebase-ai/nanoDetector.ts) | Chrome Prompt API availability & hardware detection |
| **DOM Tree Extractor** | [`domExtractor.ts`](apps/extension/entrypoints/content/domExtractor.ts) | Semantic interactive tree, ARIA labels & privacy sanitization |
| **Visual Element Highlighter** | [`domHighlighter.ts`](apps/extension/entrypoints/content/domHighlighter.ts) | High-contrast visual focus rings with 20s auto-dismissal |
| **Sandboxed DOM Action Executor** | [`domExecutor.ts`](apps/extension/entrypoints/content/domExecutor.ts) | Synthetic clicks, form inputs, and window scrolling |
| **Agent Orchestrator** | [`orchestrator.py`](backend/app/agent/orchestrator.py) | Python Strands Agent multi-step task planning |
| **Browser Execution Tools** | [`browser_tools.py`](backend/app/agent/tools/browser_tools.py) | Tool implementations (`CLICK`, `FILL`, `SCROLL`, `NAVIGATE`) |
| **Web Search & Online Research** | [`search_tools.py`](backend/app/agent/tools/search_tools.py) | DuckDuckGo & Wikipedia autonomous web research |
| **Safety Policy Engine** | [`policy_engine.py`](backend/app/security/policy_engine.py) | Risk assessment & human-in-the-loop approval gating |
| **Tasks & Tool Call Inspector** | [`TaskHistory.tsx`](apps/extension/components/TaskHistory.tsx) | UI for inspecting tool calls, targets, parameters & status |
| **Persistent Task & Tool DB** | [`task_service.py`](backend/app/services/task_service.py) & [`storage.ts`](apps/extension/services/storage.ts) | Multi-tenant SQLite database and extension local storage |
| **Multimodal Voice (TTS/STT)** | [`voice.ts`](apps/extension/services/voice.ts) | Web Speech API text-to-speech and speech-to-text |

---

### Testing Locally: Do You Need Credentials or Is It Baked In?

> [!IMPORTANT]
> **NO CREDENTIALS ARE REQUIRED TO TEST THE EXTENSION LOCALLY!**
> 
> * **Pre-Configured & Baked In**: Working Firebase AI Logic credentials, Firebase App Check tokens, and the default cloud backend endpoint (`https://recare.onrender.com`) are **baked directly into the compiled extension** (`apps/extension/.output/chrome-mv3` and `recare-chrome-extension.zip`).
> * **Instant Out-of-the-Box Testing**: Reviewers, judges, and developers can simply clone the repo, run `chrome://extensions` -> **Load unpacked** on `apps/extension/.output/chrome-mv3` (or extract the zip), and **immediately start interacting with Recare with zero API keys or environment configuration required**.
> * **Optional Custom Setup**: If you wish to build from scratch with your own Firebase project or run your own local FastAPI agent backend, you can simply edit `apps/extension/.env` and `backend/.env`.

### What Happens Based on User Hardware (GPU vs. CPU):

| Hardware Profile | What Chrome Does | How Recare Executes | User Experience |
| :--- | :--- | :--- | :--- |
| **System WITH Dedicated GPU** *(NVIDIA / AMD / Apple Silicon)* | Downloads and loads Gemini Nano model weights into GPU memory via Chrome Prompt API (`#prompt-api-for-gemini-nano`). | Runs directly on-device using local Gemini Nano (`⚡ on_device`). No webpage data or DOM is sent to any server. | Instant, zero-latency inference, 100% offline and private. |
| **System WITHOUT GPU** *(CPU-only Linux / laptops with basic integrated graphics)* | Chrome withholds the on-device execution config to prevent freezing the browser thread (reports missing execution config). | Recare's `NanoDetector` automatically detects the missing GPU runtime and seamlessly routes queries through **Firebase AI Cloud Backend** (Gemini 2.5 on Render). | Fast, full-capability agent execution. Every click, voice response, and form fill works identically with zero crashes or stalls. |

*Users can also toggle **"Only Use Local Model"** in Recare's Accessibility Settings to force strict on-device operation, or leave it unchecked for automatic hybrid switching.*

---

## Monorepo Architecture

```text
recare/
├── apps/
│   ├── extension/          # Manifest V3 Chrome Extension (WXT, React 18, Tailwind CSS)
│   │   ├── entrypoints/    # Side Panel, Background Service Worker, Content Script
│   │   ├── components/     # Accessible React UI components (Header, Composer, Approvals)
│   │   ├── features/dom/   # DOM Extractor, Visual Highlighter, Action Executor
│   │   └── services/       # Messaging, Storage, Voice, and API Client
│   │
│   └── web/                # Local test bench demo pages (Forms, Navigation, Workflows)
│
├── backend/                # Python FastAPI Backend
│   ├── app/
│   │   ├── agent/          # Strands Agents SDK orchestration, tools, and planning
│   │   ├── security/       # Policy Engine (Risk classification) & Prompt Injection Defense
│   │   ├── schemas/        # Pydantic v2 schemas for tasks, actions, and safety
│   │   └── api/routes/     # REST endpoints (/tasks, /chat, /preferences, /health)
│   └── tests/              # Pytest test suite for API, policies, and tasks
│
├── docs/                   # Full documentation guides
├── scripts/                # Development, build, and test scripts
└── package.json
```

---

## Step-by-Step Local Setup & Judge Testing Guide

> 📄 **Looking for the standalone instruction sheet?** See [**INSTRUCTIONS.md**](INSTRUCTIONS.md) in the repository root.

### ⚡ INSTALLATION INSTRUCTIONS (In 1 Minute)

#### Step 1: Download & Extract the Pre-Built Extension
1. Download `recare-chrome-extension.zip` from GitHub Releases:
   * **GitHub Releases**: [https://github.com/AIApostle/recare/releases/latest](https://github.com/AIApostle/recare/releases/latest)
   * **Direct Download Link**: [https://github.com/AIApostle/recare/raw/main/release/recare-chrome-extension.zip](https://github.com/AIApostle/recare/raw/main/release/recare-chrome-extension.zip)
2. Extract the downloaded `recare-chrome-extension.zip` file to any folder on your computer.

#### Step 2: Load Extension into Chrome (Activate Developer Mode)
1. In Google Chrome, open a new tab and paste this URL into your browser address bar:
   `chrome://extensions/`
2. Turn ON the **"Developer mode"** toggle switch in the top-right corner.
3. Click the **"Load unpacked"** button in the top-left corner.
4. Select the extracted folder (the folder containing `manifest.json`).
5. In your Chrome toolbar, click the extensions puzzle piece icon and **PIN** the green Recare icon to your toolbar.

#### Step 3: Open Recare
1. Navigate to our hosted live test bench: [https://userecare.vercel.app](https://userecare.vercel.app)
   *(You can also test on any live site such as Wikipedia, Devpost, or GitHub).*
2. Click the green Recare icon in your toolbar, or press the accessibility shortcut:
   **`Ctrl+Shift+U`** (**`Cmd+Shift+U`** on macOS).

---

### 🧪 RECOMMENDED TEST SCENARIOS FOR JUDGES

#### 1. Page Understanding & Visual Spotlighting (Guide Mode)
* **Navigate to**: [https://userecare.vercel.app/navigation.html](https://userecare.vercel.app/navigation.html)
* **Type or say**: *"What page is this and what can I do here?"*  
  *(Recare explains the interface structure in plain, accessible language).*
* **Type or say**: *"Highlight the Download Latest Statement button"*  
  *(Recare places an accessible green highlight ring with 20s auto-dismiss over the target).*

#### 2. Autonomous Browser Actions (Auto Mode)
* Switch to **"Auto"** mode using the pill selector under the header (or say *"switch to auto"*).
* **Type or say**: *"Click on the Transactions tab"*  
  *(Recare autonomously locates the tab, triggers the click, settles the DOM, and confirms).*
* **Type or say**: *"Click download latest statement"*  
  *(Recare clicks the button and displays the in-page confirmation banner).*

#### 3. Online Web Search & Live Research
* **Type or say**: *"Can you research the health benefits of eating blueberries online for me?"*  
  *(Recare invokes its web search tool, queries the internet, and returns a structured research summary).*

#### 4. Task History & Tool Call Inspection
* Click the clock/counter icon in the header and switch to the **"Tasks"** tab.
* Open any recorded task and expand **"Tool Calls"** to inspect each browser action (`CLICK`, `NAVIGATE`, `SEARCH`, `HIGHLIGHT`), target CSS selectors, parameters, execution timestamps, and success status.

#### 5. Voice Interaction & Accessibility Settings
* **Activating Voice Input**:
  * **Option A (Microphone Button)**: In the chat input box at the bottom, click the Microphone icon. A menu appears where you can choose:
    * **"Transcribe"** (dictates speech directly into the input box)
    * **"Record & Send"** (sends audio directly to Gemini)
    * **"Live Voice Chat"** (starts a continuous, hands-free conversational loop)
  * **Option B (Text Command)**: In the message box, simply type *"enable voice"* or *"turn on voice"*.
  * **Option C (Settings Menu)**: Click the Gear icon in the top header and toggle **"Voice Responses"** to ON.
* **Read Aloud (TTS)**: Click the speaker icon on any assistant message to hear it read aloud immediately.
* **Visual Accessibility**: Click the Gear icon in the header to adjust Text Size (Large/XL), High Contrast Mode, Dyslexia Font, or Speech Speed (0.5x - 2.0x).

#### 6. Offline / On-Device Inference (Optional)
If your system has Chrome Prompt API enabled (`chrome://flags/#prompt-api-for-gemini-nano`), open Settings and select **"Prefer On-Device (Gemini Nano)"** to experience 100% private, local page understanding without cloud transmission. For a comprehensive walkthrough and troubleshooting, see [LOCAL_MODEL_SETUP.md](LOCAL_MODEL_SETUP.md).

---

### Full Local Developer Setup Guide (Optional)

Follow this guide if you wish to run the local FastAPI backend server or compile the extension from source.

### 1. System Requirements & Prerequisites
Before starting, ensure you have the following installed:
* **Node.js**: Version 20 LTS or higher (`node -v`)
* **pnpm**: Version 9 or higher (`npm install -g pnpm`)
* **Python**: Version 3.11 or higher (`python3 --version`)
* **uv** (recommended Python package manager):
  ```bash
  # Linux / macOS
  curl -LsSf https://astral.sh/uv/install.sh | sh
  # Or via pip
  pip install uv
  ```
* **Google Chrome**: Version 128 or higher (Stable, Beta, or Canary)
* **Git**: (`git --version`)

---

### 2. Clone the Repository
Open your terminal and clone the repository:
```bash
git clone https://github.com/AIApostle/recare.git
cd recare
```

---

### 3. Configure Environment Variables

#### A. Backend Environment (`backend/.env`)
Copy the backend example file:
```bash
cp backend/.env.example backend/.env
```
Open `backend/.env` in your editor and provide your **Gemini API Key**:
```env
# Get a free API key at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Model settings
MODEL_PROVIDER=gemini
MODEL_NAME=gemini-2.5-flash

# Local SQLite Database (auto-generated, zero setup needed)
DATABASE_URL=sqlite+aiosqlite:///./recare.db
PORT=8000
HOST=127.0.0.1
```

#### B. Extension Environment (`apps/extension/.env`)
Copy the extension example file:
```bash
cp apps/extension/.env.example apps/extension/.env
```
For local development, you can point to your local FastAPI backend or keep the default cloud URL:
```env
# Point to your local FastAPI backend server:
VITE_RECARE_API_URL=http://127.0.0.1:8000

# Or point to the live Render cloud deployment:
# VITE_RECARE_API_URL=https://recare.onrender.com

# Firebase Client Configuration (Pre-configured for testing)
VITE_FIREBASE_API_KEY=AIzaSyAuWJGDMfc6FYY62wM-oZbjncLESfjVmHg
VITE_FIREBASE_AUTH_DOMAIN=recare-extension.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=recare-extension
VITE_FIREBASE_STORAGE_BUCKET=recare-extension.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=489837323041
VITE_FIREBASE_APP_ID=1:489837323041:web:31b586adceff14f2505460
VITE_FIREBASE_APPCHECK_DEBUG_TOKEN=B6BF7085-A92B-4710-8F59-490B70F5FCC2
```

> [!TIP]
> **Testing without running a local backend**: You can test the extension immediately without running any Python backend by using the pre-built extension in `apps/extension/.output/chrome-mv3` or keeping `VITE_RECARE_API_URL=https://recare.onrender.com`. All Firebase AI credentials and cloud endpoints are pre-baked into the extension build.

---

### 4. Install Dependencies

Install frontend dependencies from the repository root:
```bash
pnpm install
```

Set up the backend virtual environment:
```bash
cd backend
uv sync
cd ..
```
*(Alternative without `uv`)*:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cd ..
```

---

### 5. Start the Local Backend Server

In your first terminal, start the FastAPI agent server:
```bash
pnpm backend:dev
```
*(Or directly from `backend/`: `cd backend && uv run uvicorn app.main:app --reload --port 8000`)*

Verify that the backend is running:
```bash
curl http://127.0.0.1:8000/health
# Response: {"status":"healthy"}
```

---

### 6. Build or Run the Chrome Extension

#### Option A: Production Build (Recommended for first test)
```bash
pnpm build:extension
```
This generates the unpacked Chrome extension in `apps/extension/.output/chrome-mv3`.

#### Option B: Live Development Mode (Hot-Reloading)
```bash
pnpm dev:extension
```

---

### 7. Load the Extension into Google Chrome

1. Open Google Chrome and go to `chrome://extensions`.
2. Toggle on **Developer mode** in the upper right corner.
3. Click **Load unpacked** in the top left corner.
4. Select the directory:
   ```text
   <path-to-your-cloned-folder>/recare/apps/extension/.output/chrome-mv3
   ```
5. You should now see **Recare — AI Browser Agent** in your list of extensions.
6. Click the extension puzzle piece icon in your Chrome toolbar and click the **Pin** icon next to Recare.

---

### 8. Start the Local Test Bench (Optional)

In another terminal, start the included local test bench:
```bash
pnpm demo:serve
```
This serves interactive accessibility test pages at `http://localhost:3000`.

---

### 9. Launching & Testing Recare

1. In Chrome, open any website (e.g. `http://localhost:3000` or `https://en.wikipedia.org`).
2. Open the Recare side panel by:
   - Clicking the pinned **Recare icon** in the Chrome toolbar, or
   - Pressing the accessibility shortcut: `Ctrl+Shift+U` (or `Cmd+Shift+U` on macOS).
3. Try any of the following interactions:
   - **Page Understanding**: Ask *"What page are we on right now?"* or *"Summarize this page in plain language."*
   - **Visual Guidance (Guide Mode)**: Say *"Highlight the search button"* or *"Show me where the submit button is."*
   - **Form Assistance (Assist / Auto Mode)**: Switch to Assist mode and ask *"Fill out the contact form with sample information."*
   - **Autonomous Research**: Ask *"Research how renewable energy works and prepare a downloadable document."*
   - **Voice Interaction**: Click the microphone icon to transcribe speech or send raw voice audio.

---

### 10. Enabling Local Gemini Nano in Chrome (Optional for On-Device Privacy)

> 📖 **Full Step-by-Step Guide**: See [LOCAL_MODEL_SETUP.md](LOCAL_MODEL_SETUP.md) for detailed instructions, hardware criteria, and troubleshooting tips.

If you wish to test Chrome's built-in on-device Gemini Nano without sending page context to cloud servers:
1. Open Chrome and navigate to `chrome://flags/#prompt-api-for-gemini-nano`. Set it to **Enabled**.
2. Navigate to `chrome://flags/#optimization-guide-on-device-model`. Set it to **Enabled BypassPerfRequirement**.
3. Relaunch Chrome.
4. Go to `chrome://components`, locate **Optimization Guide On Device Model**, and click **Check for update** (requires ~22 GB free disk space buffer).
5. Open Recare Settings (Gear icon) -> Under Inference Mode select **"Prefer On-Device (Gemini Nano)"**.
6. Once downloaded, Recare automatically detects `⚡ on_device` inference with zero latency!

> [!NOTE]
> If your system does not meet hardware requirements or has no dedicated GPU, Chrome skips on-device Nano to prevent browser lag. Recare automatically handles this: it routes queries through Cloud AI seamlessly with zero manual configuration. Detailed bypass instructions are available in [LOCAL_MODEL_SETUP.md](LOCAL_MODEL_SETUP.md).

---

### 11. Running the Automated Test Suites

Verify all components are operating correctly:
```bash
# Run all test suites:
./scripts/test.sh

# Or run individual test suites:
pnpm test:extension   # Vitest unit tests (DOM extraction, action execution, Firebase AI)
pnpm test:backend     # Pytest backend tests (FastAPI routes, multi-tenancy, safety policies)
pnpm test:e2e         # Playwright end-to-end browser tests
```

---

### 12. Troubleshooting & Common Questions

* **Side Panel Won't Open**: Chrome restricts extension side panels on internal `chrome://` and `about:` pages. Open a normal web URL like `http://localhost:3000` or `https://google.com` before clicking the icon.
* **Microphone Input Not Working**: Click the **"Allow Mic"** button in Recare's voice notice banner, or go to `chrome://settings/content/microphone` to ensure Chrome has microphone access.
* **Switching Backend URL**: If you want to switch between your local server and the hosted cloud backend, open the **Settings** modal (gear icon at the top of the side panel) and update the backend URL.
* **Database Reset**: The local SQLite database is stored at `backend/recare.db`. If you ever need a fresh start, simply delete that file and restart the backend.

---

## Verification & Demonstrations

The included test bench (`apps/web/public/index.html`) demonstrates:
1. **Form Completion** (`form.html`): Form field detection, auto-fill, and submission verification.
2. **Navigation & Highlights** (`navigation.html`): Tabs, menus, and visual control highlighting.
3. **Multi-Step Checkout** (`workflow.html`): Sequential steps pausing for user approval on consequential payment.
4. **Dynamic Application** (`dynamic.html`): React/SPA-style asynchronous DOM updates.
5. **Inaccessible Interface** (`inaccessible.html`): Semantic heuristic extraction on non-standard div controls.
6. **Prompt Injection Defense** (`injection.html`): Adversarial payload filtering verifying that webpage text cannot hijack agent directives.

---

## License

This project is open-source and licensed under the **[Apache License 2.0](LICENSE)**.  
See the full [LICENSE](LICENSE) file for complete terms and permissions.

Copyright (c) 2026 Acha Saviour Ikhamate (AI Apostle). All rights reserved.
