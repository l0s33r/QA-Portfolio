# Mobile Testing Guide

> This document explains how mobile testing is organized in the repository, from scratch or as a refresher:
> Playwright emulation, configuring Android Studio and Xcode for real devices, Appium, and TestFlight.
> It is intended to help you quickly recover context after a month away.

## 1. Repository Contents

| Approach | Tool | Code Location | Actually Run |
| :--- | :--- | :--- | :--- |
| Device emulation | Playwright + Pytest | `conftest.py`, `test_mobile.py` | ✅ Yes (4 profiles × 8 tests) |
| Profile/network generator | Python (stdlib) | `generate_mobile_data.py` | ✅ Yes |
| Real device template | Appium capabilities | `Appium_Capabilities.md` | ⏳ Template; code not added |
| Test plan and device matrix | Markdown | `Mobile_Test_Plan.md` | ✅ |
| Checklist | Markdown | `Mobile_Checklist.md` | ✅ |

## 2. Quick Start (Emulation Without Physical Devices)

```bash
# 1. Dependencies (from the repository root)
pip install -r 05_Automation/requirements.txt
playwright install chromium

# 2. Generate device profile data
cd 12_Mobile_Testing
python generate_mobile_data.py

# 3. Run mobile tests
python -m pytest
```

Expected result: `20 passed / 12 xfailed in ~30s` (the 12 xfails are known defect BUG-010, touch targets < 44×44 px).

Run logs: `artifacts/mobile-run.log`; first run (with errors): `artifacts/mobile-first-run.log`.

## 3. Android Studio — Mobile Testing Setup

Android Studio is required when testing physical Android devices or emulators via Appium/ADB.

### 3.1 Installation

1. Download Android Studio: https://developer.android.com/studio
2. Install it, selecting these components during initial setup:
   - Android SDK
   - Android SDK Command-line Tools (latest)
   - Android SDK Platform-Tools (adb, fastboot)
   - Android Emulator
   - One or more system images (for example, Android 14, API 34)

### 3.2 Environment Variables (Windows/macOS/Linux)

Add these to `~/.bashrc`, `~/.zshrc`, or system environment variables:

```bash
export ANDROID_HOME=$HOME/Library/Android/sdk        # macOS
# export ANDROID_HOME=$HOME/Android/Sdk              # Linux
# set ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk        # Windows (PowerShell: [Environment]::SetEnvironmentVariable)

export PATH=$PATH:$ANDROID_HOME/platform-tools        # adb
export PATH=$PATH:$ANDROID_HOME/tools                 # emulator, avdmanager
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin  # sdkmanager
```

Verify:

```bash
adb version
sdkmanager --version
emulator -list-avds
```

### 3.3 Create an Emulator (AVD)

```bash
# List available system images
sdkmanager --list | grep "system-images"

# Install image (example)
sdkmanager "system-images;android-34;google_apis_playstore;x86_64"

# Create a virtual device
avdmanager create avd -n Pixel_7_API34 -k "system-images;android-34;google_apis_playstore;x86_64" -d "pixel_7"

# Launch emulator
emulator -avd Pixel_7_API34
```

### 3.4 Connect a Real Android Device

1. Enable USB debugging (Developer options → USB debugging).
2. Connect the cable and authorize debugging on the device screen.
3. Check `adb devices` — the device should appear with status `device`.

## 4. Xcode — Setup for iOS Testing

Xcode is required for testing physical iPhones/iPads and iOS simulators (Safari, WebKit).

### 4.1 Installation

1. Xcode requires macOS. Install it from the Mac App Store: https://apps.apple.com/app/xcode/id497799835
2. After installation, launch Xcode once to install additional components and Xcode Command Line Tools.
3. Accept the license:
   ```bash
   sudo xcodebuild -license accept
   ```

### 4.2 Command Line Tools

```bash
xcode-select --install
xcodebuild -version
```

### 4.3 iOS Simulator

```bash
# List simulators
xcrun simctl list devices

# Launch an iPhone 15 simulator (iOS 17)
open -a Simulator --args -CurrentDeviceUDID <UDID>
```

### 4.4 Real iOS Device

1. Connect the iPhone to the Mac via USB.
2. Choose `Window → Devices and Simulators` in Xcode.
3. Ensure the device trusts the computer (a prompt appears on the iPhone).
4. Running WebDriverAgent (Appium) on a physical device requires an Apple Developer account and a signed profile.

## 5. Appium — Physical Device Tests

The repository contains ready-to-use capabilities in `Appium_Capabilities.md` (a template; code is omitted to avoid maintaining unused code without a device farm).

### 5.1 Install Appium

```bash
npm install -g appium
appium driver install uiautomator2   # Android
appium driver install xcuitest       # iOS
appium server                        # Start the server (default http://localhost:4723)
```

### 5.2 Capabilities — Examples

Android (real device):

```json
{
  "platformName": "Android",
  "automationName": "UiAutomator2",
  "deviceName": "Pixel 7",
  "udid": "<device-udid>",
  "browserName": "Chrome"
}
```

iOS (real device, Safari):

```json
{
  "platformName": "iOS",
  "automationName": "XCUITest",
  "deviceName": "iPhone 12",
  "udid": "<device-udid>",
  "browserName": "Safari"
}
```

### 5.3 Why the Repository Currently Uses Emulation Only

Playwright emulation in Chromium is fast and stable in public CI, but **it is not actual Safari/iOS**.
Testing WebKit, Face ID, gestures with inertia, interruptions (calls, notifications), and real network behavior requires physical devices, Appium, and a self-hosted runner.

## 6. TestFlight — Distribute iOS Builds to Testers

TestFlight is Apple's beta-testing platform for iOS/iPadOS apps before their App Store release.

### 6.1 Prerequisites

- Paid Apple Developer account.
- App created in App Store Connect (https://appstoreconnect.apple.com).
- Xcode to archive and upload builds.

### 6.2 Upload a Build to TestFlight

1. In Xcode, choose Generic iOS Device (or Any iOS Device) as the target.
2. `Product → Archive` creates an `.xcarchive`.
3. Open Organizer (`Window → Organizer`), select the archive, and click `Distribute App`.
4. Select `App Store Connect` and follow the upload wizard.
5. The build is processed, typically taking 10–30 minutes.

### 6.3 Add Testers

1. App Store Connect → `TestFlight` → `Internal Testing` (up to 25 users with ASC access) or `External Testing` (up to 10,000, requires Apple review).
2. Add email addresses.
3. Testers receive an email invitation → install TestFlight from the App Store → accept the invitation.

### 6.4 What to Test Through TestFlight

- Over-the-air (OTA) installation and updates.
- Behavior on physical devices running different iOS versions.
- Push notifications, camera and location access (permissions are actually requested).
- Background launch, memory termination, network switching.

## 7. Run Structure in the Repository (Reference)

```
12_Mobile_Testing/
├── test_mobile.py              # 8 tests × 4 profiles (parametrized fixtures)
├── conftest.py                 # mobile_page fixture → (page, profile)
├── generate_mobile_data.py     # 5 device profiles, 5 networks, 4 locales (seed=42)
├── Mobile_Test_Plan.md         # Emulation vs real-device strategy, matrix
├── Mobile_Checklist.md         # Checklist M-01…M-26 with statuses
├── Appium_Capabilities.md      # Capability templates for real Android/iOS devices
├── pytest.ini                  # mobile, known_bug markers
├── artifacts/
│   ├── mobile-test-data.json   # Generated profiles
│   ├── mobile-first-run.log    # First run (4 failed / 20 passed / 8 xfailed)
│   └── mobile-run.log          # Final run (20 passed / 12 xfailed)
```

### xfail Explained

The three touch-target size tests are marked `@pytest.mark.xfail(strict=True)` with reason `BUG-010`.
Tests remain green while the bug is open (expected failure). Once touch targets are ≥ 44×44 px, pytest reports `XPASS (strict)`, indicating that `xfail` must be removed. See the "After BUG-010 Is Fixed" section in `README.md`.

## 8. CI for Mobile Tests

The `mobile-tests` job in `.github/workflows/automation-ci.yml`:

1. Installs Python + Playwright + Chromium.
2. Generates profiles (`generate_mobile_data.py`).
3. Runs `python -m pytest` in `12_Mobile_Testing`.
4. Uploads the `mobile-results` artifact (`12_Mobile_Testing/artifacts/`).

Real devices (Android Studio/Xcode/Appium) are not used in public CI; a self-hosted runner with connected devices is required.

## 9. Refresher Checklist for Returning After a Month

- [ ] Run emulation: `pip install -r 05_Automation/requirements.txt && playwright install chromium && cd 12_Mobile_Testing && python generate_mobile_data.py && python -m pytest`
- [ ] Review logs: `artifacts/mobile-run.log`
- [ ] Review profiles: `artifacts/mobile-test-data.json` (5 devices, iOS/Android)
- [ ] Review defects: BUG-010 (touch targets < 44 px), BUG-007 (closed as Not a Bug)
- [ ] Real Android: Android Studio → SDK Platform-Tools → `adb devices`
- [ ] Real iOS: Xcode → Devices and Simulators → trust device
- [ ] Appium: `appium driver install uiautomator2 | xcuitest`, capabilities from `Appium_Capabilities.md`
- [ ] TestFlight: Xcode Archive → Distribute App → App Store Connect → TestFlight → add testers by email
