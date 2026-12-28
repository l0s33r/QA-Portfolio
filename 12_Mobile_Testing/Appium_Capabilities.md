# Appium Capabilities (Real Devices)

> This is the next step after Playwright emulation. Physical devices were not used in the run;
> the configuration is provided as a ready-to-use device-farm template.

## Basic Capabilities (Android, Real Device)

```json
{
  "platformName": "Android",
  "platformVersion": "14",
  "deviceName": "Pixel 7",
  "udid": "<device-udid>",
  "automationName": "UiAutomator2",
  "appPackage": "com.android.chrome",
  "appActivity": "com.google.android.apps.chrome.Main",
  "browserName": "Chrome",
  "noReset": true,
  "newCommandTimeout": 120
}
```

## iOS (Real Device, Safari)

```json
{
  "platformName": "iOS",
  "platformVersion": "17.4",
  "deviceName": "iPhone 12",
  "udid": "<device-udid>",
  "automationName": "XCUITest",
  "browserName": "Safari",
  "noReset": true,
  "newCommandTimeout": 120
}
```

## What Requires a Physical Device?

| Scenario | Why Emulation Is Insufficient |
| :--- | :--- |
| Swipe/pinch gestures | Tap emulation exists but not genuine inertia |
| Interruptions: calls, notifications | Requires a real OS |
| Biometrics (Face ID / fingerprint) | Unavailable in browser emulation |
| Real 2G/3G network and switching | DevTools throttling is an approximation |
| Battery and thermal throttling | Hardware-dependent |
| WebKit/Safari vs Chromium | Playwright's iOS emulation in this project still runs in Chromium |

## CI Integration

Real devices require a separate runner with connected hardware (e.g., a self-hosted GitHub Actions runner and Appium server).
Public CI uses emulation only for speed and stability.

## Why Appium Code Is Not Included Yet

Avoid maintaining unused code that nobody runs. When a device farm becomes available,
connect these capabilities to the tests in `test_mobile.py` by replacing the browser fixture.
