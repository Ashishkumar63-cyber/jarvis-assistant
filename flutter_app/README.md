# Jarvis Flutter App

Mobile UI for Jarvis AI Assistant running on Redmi Pad 2.

## Features

- 🎤 Voice input with "Jarvis" wake word detection
- 🔊 Text-to-Speech responses
- 🎨 Beautiful dark theme optimized for tablets
- 📱 Responsive design for Redmi Pad 2 screen size
- 🌐 Connects to FastAPI backend

## Installation

```bash
cd flutter_app
flutter pub get
```

## Running

```bash
flutter run
```

## Configuration

Edit `lib/main.dart` and update the backend URL:

```dart
final String _backendUrl = 'http://192.168.x.x:8000'; // Your computer's IP
```

## Architecture

- **Speech Recognition**: Uses `speech_to_text` package
- **Text-to-Speech**: Uses `flutter_tts` package
- **Backend Communication**: HTTP requests to FastAPI server
- **State Management**: Flutter StatefulWidget

## Permissions Required

- Microphone access
- Internet connectivity
- Storage (for TTS data)

## Troubleshooting

### Backend connection fails?
1. Check your computer's IP address
2. Update the URL in `main.dart`
3. Ensure backend is running: `python main.py`
4. Check firewall settings

### Microphone not detected?
1. Grant microphone permissions to Termux
2. Use `termux-microphone-record` to test
3. Restart the app
