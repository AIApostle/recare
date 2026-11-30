# Recare — Installation & Testing Instructions (In 1 Minute)

> **Zero Credentials Required**: No account creation, login, or API keys are required to test. All Firebase AI Logic keys, App Check tokens, and cloud backend endpoints are pre-baked into the extension build.
> **Supported Browsers**: Google Chrome or any Chromium-based browser (Brave, Edge, etc.).

---

## ⚡ INSTALLATION INSTRUCTIONS (In 1 Minute)

### Step 1: Download & Extract the Pre-Built Extension
1. Download `recare-chrome-extension.zip` from GitHub Releases:
   * **GitHub Releases**: [https://github.com/AIApostle/recare/releases/latest](https://github.com/AIApostle/recare/releases/latest)
   * **Direct Download Link**: [https://github.com/AIApostle/recare/raw/main/release/recare-chrome-extension.zip](https://github.com/AIApostle/recare/raw/main/release/recare-chrome-extension.zip)
2. Extract the downloaded `recare-chrome-extension.zip` file to any folder on your computer.

### Step 2: Load Extension into Chrome (Activate Developer Mode)
1. In Google Chrome, open a new tab and paste this URL into your browser address bar:
   `chrome://extensions/`
2. Turn ON the **"Developer mode"** toggle switch in the top-right corner.
3. Click the **"Load unpacked"** button in the top-left corner.
4. Select the extracted folder (the folder containing `manifest.json`).
5. In your Chrome toolbar, click the extensions puzzle piece icon and **PIN** the green Recare icon to your toolbar.

### Step 3: Open Recare
1. Navigate to our hosted live test bench: [https://userecare.vercel.app](https://userecare.vercel.app)
   *(You can also test on any live site such as Wikipedia, Devpost, or GitHub).*
2. Click the green Recare icon in your toolbar, or press the accessibility shortcut:
   **`Ctrl+Shift+U`** (**`Cmd+Shift+U`** on macOS).

---

## 🧪 RECOMMENDED TEST SCENARIOS FOR JUDGES

### 1. Page Understanding & Visual Spotlighting (Guide Mode)
* **Navigate to**: [https://userecare.vercel.app/navigation.html](https://userecare.vercel.app/navigation.html)
* **Type or say**: *"What page is this and what can I do here?"*  
  *(Recare explains the interface structure in plain, accessible language).*
* **Type or say**: *"Highlight the Download Latest Statement button"*  
  *(Recare places an accessible green highlight ring with 20s auto-dismiss over the target).*

### 2. Autonomous Browser Actions (Auto Mode)
* Switch to **"Auto"** mode using the pill selector under the header (or say *"switch to auto"*).
* **Type or say**: *"Click on the Transactions tab"*  
  *(Recare autonomously locates the tab, triggers the click, settles the DOM, and confirms).*
* **Type or say**: *"Click download latest statement"*  
  *(Recare clicks the button and displays the in-page confirmation banner).*

### 3. Online Web Search & Live Research
* **Type or say**: *"Can you research the health benefits of eating blueberries online for me?"*  
  *(Recare invokes its web search tool, queries the internet, and returns a structured research summary).*

### 4. Task History & Tool Call Inspection
* Click the clock/counter icon in the header and switch to the **"Tasks"** tab.
* Open any recorded task and expand **"Tool Calls"** to inspect each browser action (`CLICK`, `NAVIGATE`, `SEARCH`, `HIGHLIGHT`), target CSS selectors, parameters, execution timestamps, and success status.

### 5. Voice Interaction & Accessibility Settings
* **Activating Voice Input**:
  * **Option A (Microphone Button)**: In the chat input box at the bottom, click the Microphone icon. A menu appears where you can choose:
    * **"Transcribe"** (dictates speech directly into the input box)
    * **"Record & Send"** (sends audio directly to Gemini)
    * **"Live Voice Chat"** (starts a continuous, hands-free conversational loop)
  * **Option B (Text Command)**: In the message box, simply type *"enable voice"* or *"turn on voice"*.
  * **Option C (Settings Menu)**: Click the Gear icon in the top header and toggle **"Voice Responses"** to ON.
* **Read Aloud (TTS)**: Click the speaker icon on any assistant message to hear it read aloud immediately.
* **Visual Accessibility**: Click the Gear icon in the header to adjust Text Size (Large/XL), High Contrast Mode, Dyslexia Font, or Speech Speed (0.5x - 2.0x).

---

## 💡 OFFLINE / ON-DEVICE INFERENCE (GEMINI NANO)

Recare supports **100% private, on-device AI inference** using Chrome's built-in **Gemini Nano** via the Chrome Prompt API.

> 📖 **Full Detailed Guide:** See [**LOCAL_MODEL_SETUP.md**](LOCAL_MODEL_SETUP.md) for complete hardware requirements, flags, and troubleshooting.

### Quick Setup Steps:
1. **Enable Flags in Chrome**:
   * Open `chrome://flags/#prompt-api-for-gemini-nano` → Set to **Enabled**.
   * Open `chrome://flags/#optimization-guide-on-device-model` → Set to **Enabled BypassPerfRequirement** *(avoids config errors on laptops/Linux)*.
   * Click **Relaunch** to restart Chrome.
2. **Download Model Weights**:
   * Open `chrome://components` in Chrome.
   * Locate **"Optimization Guide On Device Model"** and click **"Check for update"** until the version changes from `0.0.0.0` to a current version number.
3. **Activate in Recare**:
   * Open Recare Settings (Gear icon) → select **"Prefer On-Device (Gemini Nano)"** or check **"Only Use Local Model"** for strict 100% offline privacy.
   * Click **"Test Local Model"** to verify on-device inference!
