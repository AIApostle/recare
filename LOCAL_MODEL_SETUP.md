# How to Set Up the Local Model (Gemini Nano) Step-by-Step

Recare is powered by a **Hybrid AI Architecture**: it can run **100% locally on your computer** using Google Chrome's built-in **Gemini Nano** through Chrome's Prompt API (`window.ai`).

When running on-device:
* 🔒 **100% Private**: Your page content, text, and data never leave your browser.
* ⚡ **Instant Response**: Zero network latency.
* 📴 **Offline Capable**: Works even without an internet connection.

---

## 📋 Prerequisites & Hardware Requirements

1. **Google Chrome**: Version 128 or newer (Chrome Stable, Beta, Dev, or Canary).
2. **Free Disk Space**: At least **22 GB** of free disk space on your drive (Chrome checks for this disk space buffer before downloading the ~1.5 GB model weights).
3. **Graphics (GPU)**:
   * **Supported GPUs**: NVIDIA GeForce / RTX, AMD Radeon, Intel Arc, or Apple Silicon (M1/M2/M3/M4).
   * **Systems without high-end GPUs (Laptops/Linux)**: By following Step 2 below, Chrome will bypass the GPU performance check so Gemini Nano can run smoothly.

---

## 🚀 Step-by-Step Setup Guide (Takes Under 3 Minutes)

### Step 1: Enable the Chrome Prompt API Flag
1. Open Google Chrome.
2. In the Chrome address bar, copy and paste this URL, then press **Enter**:
   ```text
   chrome://flags/#prompt-api-for-gemini-nano
   ```
3. Locate **Prompt API for Gemini Nano**.
4. In the dropdown menu on the right, change **Default** to **Enabled**.

---

### Step 2: Bypass the Hardware Performance Check
This is the most critical step to prevent the `"missing execution config"` error on laptops and Linux:
1. In your Chrome address bar, copy and paste this URL, then press **Enter**:
   ```text
   chrome://flags/#optimization-guide-on-device-model
   ```
2. Locate **Enables optimization guide on device**.
3. In the dropdown menu on the right, change it to:
   ```text
   Enabled BypassPerfRequirement
   ```
4. Click the blue **Relaunch** button at the bottom of the screen to restart Chrome.

---

### Step 3: Trigger the Model Download in Chrome Components
Chrome downloads the Gemini Nano weights in the background:
1. In your Chrome address bar, copy and paste this URL, then press **Enter**:
   ```text
   chrome://components
   ```
2. Press `Ctrl + F` (or `Cmd + F` on Mac) and search for:
   ```text
   Optimization Guide On Device Model
   ```
3. Click the **"Check for update"** button under it.
4. Watch the status:
   * It will show **"Downloading"** while fetching the model.
   * Once finished, the status will show **"Up-to-date"**, and the version number will change from `0.0.0.0` to a real version (e.g. `2024.11.x.x`).
   *(Note: This download takes about 1-3 minutes depending on your internet connection).*

---

### Step 4: Verify in Chrome Internal Diagnostics (Optional)
To verify that Chrome has loaded the model into memory:
1. Open this URL in Chrome:
   ```text
   chrome://on-device-internals
   ```
2. Click the **Model Status** tab.
3. Look for **Model status: Ready** or check that the Optimization Guide model path is loaded.

---

### Step 5: Activate and Test in the Recare Extension
1. Open the Recare side panel by clicking the **Recare icon** in your toolbar (or press `Ctrl+Shift+U` / `Cmd+Shift+U`).
2. Click the **Gear icon (Settings)** in the top header.
3. Under **Inference Mode**, choose:
   * **Prefer On-Device (Gemini Nano)**: Prioritizes on-device Nano for page explanations, and seamlessly falls back to cloud for external web searches.
   * Or check **"Only Use Local Model"**: Enforces 100% strict offline mode where zero data is transmitted over the network.
4. Click **"Set Up Local Model"** → Click the blue **"Test Local Model"** button.
5. You will see:
   ```text
   ⚡ Local on-device reply (120ms): "On-device Gemini Nano inference is active and verified."
   ```

---

## 🛠️ Troubleshooting & Frequently Asked Questions

### Q1: The version in `chrome://components` stays at `0.0.0.0` and won't download.
* **Check Disk Space**: Chrome strictly requires at least **22 GB of free drive space** before it initiates the download. Free up drive space if needed.
* **Metered Connection**: Ensure your Wi-Fi or Ethernet connection is not set to "Metered" in OS network settings.
* **Relaunch**: Fully close Chrome (`Ctrl+Q` or `Cmd+Q`) and reopen it, then click "Check for update" again.

### Q2: It says "execution config is not available".
* Make sure you completed **Step 2**: set `chrome://flags/#optimization-guide-on-device-model` to **"Enabled BypassPerfRequirement"** and clicked **Relaunch**.

### Q3: What if my computer cannot run Gemini Nano?
* **Zero Configuration Needed**: Recare features an intelligent fallback system. If Chrome's on-device model is unavailable or still downloading, Recare automatically routes requests through **Firebase AI Cloud Backend** (Gemini 2.5 Flash). You can use all features, clicks, and page explanations immediately without any setup!
