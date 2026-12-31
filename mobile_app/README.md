# YatraMitra Nepal Mobile Application

This Flutter project contains Provider-based foundation and connected feature
providers for authentication, destinations, itineraries, budgets, travel plans,
matching, join requests, reviews, notifications and profiles.

Architecture:

```text
UI -> ChangeNotifier Provider -> Repository -> API Provider -> Django API
```

## Foundation

- Provider and `ChangeNotifier`
- Central Dio API service
- Secure token storage
- GoRouter authentication/onboarding/main routing
- Nepal trekking-inspired theme
- Reusable loading, error, empty, button and text-field widgets
- Five-item main navigation shell
- Separate feature provider folders

## FVM

The project is pinned to Flutter 3.35.4 in `.fvmrc`.

## Commands

```bash
fvm flutter pub get
fvm flutter analyze
fvm flutter test
fvm flutter run
```
