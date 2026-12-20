# Android setup and troubleshooting (Windows)

Notes from the first Android emulator run (December 2026). Follow them if the mobile app will not build or sign in.

## Requirements
- Android Studio with SDK platform 36 and NDK `28.2.13676358` (Gradle installs CMake 3.22.1 itself).
- Install the NDK from the command line with `sdkmanager "ndk/28.2.13676358"` (note the slash; the new SDK tool no longer accepts the old `ndk;...` form), or Android Studio > SDK Manager > SDK Tools > Show Package Details > NDK (Side by side).
- The backend must be running before you sign in (`python -m uvicorn app.main:app --reload`, run from `backend/`).

## Run the app on the emulator
From the `mobile_app` folder run: `flutter run -d emulator-5554 --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1`

`10.0.2.2` is how the emulator reaches your PC. Sign in with a login ID such as `p.ali` or `t.ahmed`, not an email address. The first build takes 5-15 minutes.

## Problems and fixes
**Emulator exits with code 1 / "Not enough space to create userdata partition".**
The virtual phone needs about 12 GB free on the drive that holds it. Move it to another drive: copy `%USERPROFILE%\.android\avd` to `D:\AndroidAVD`, change the `path=` line in each `.ini` file there to `D:\AndroidAVD\...`, then run `setx ANDROID_AVD_HOME "D:\AndroidAVD"` and open a new terminal.

**See the real emulator error.**
`flutter emulators --launch` hides it. Run `emulator.exe -avd <name>` from `%LOCALAPPDATA%\Android\Sdk\emulator` instead. Leave that terminal open; closing it shuts the phone down. The first boot is slow; tap Wait if "Google Play services isn't responding" appears.

**`flutter devices` does not list the emulator.**
Make sure the phone window is still open, then restart adb: `adb kill-server`, `adb start-server`, `adb devices`.

**Build sits on "Running Gradle task assembleDebug" for a long time.**
Check `%USERPROFILE%\.gradle\wrapper\dists\...\gradle-9.3.1-all.zip.part`. If it stays at 0 bytes, the download stalled. Download it yourself with `curl.exe -L -C - -o <path to gradle-9.3.1-all.zip> https://services.gradle.org/distributions/gradle-9.3.1-all.zip` (rerun the same command to resume), then run the app again.

**"Android sdkmanager did not install NDK ... Package ndk not found".**
Install the NDK manually as described under Requirements.

**"Dependency ':flutter_plugin_android_lifecycle' requires ... compile against version 36" (file_picker).**
Fixed in `mobile_app/android/build.gradle.kts`, which forces plugins to compile against API 36. Keep that block above the `evaluationDependsOn` block.

**"Cannot reach the server" on the login screen.**
The backend is not running, or the app was started without `--dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1`.

**"Invalid login ID or password".**
The field expects the login ID (`admin`, `t.ahmed`, `p.ali`), not the email, and the password from `SEED_DEFAULT_PASSWORD` in `backend/.env`. Parent accounts only work in the mobile app and admin accounts only on the web.