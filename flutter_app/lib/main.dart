import 'package:flutter/material.dart';
import 'services/speech_service.dart';
import 'services/api_service.dart';
import 'config.dart';

void main() {
  runApp(const JarvisApp());
}

class JarvisApp extends StatelessWidget {
  const JarvisApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Jarvis Assistant',
      theme: ThemeData(
        brightness: Brightness.dark,
        primarySwatch: Colors.blue,
        useMaterial3: true,
      ),
      home: const JarvisHome(),
    );
  }
}

class JarvisHome extends StatefulWidget {
  const JarvisHome({Key? key}) : super(key: key);

  @override
  State<JarvisHome> createState() => _JarvisHomeState();
}

class _JarvisHomeState extends State<JarvisHome> {
  final SpeechService _speechService = SpeechService();
  bool _isJarvisActive = false;
  bool _isListening = false;
  String _userInput = '';
  String _jarvisResponse =
      'Say "Jarvis" to activate me, Sir. | मुझे सक्रिय करने के लिए "जरविस" कहें, सर।';
  bool _backendConnected = false;
  String _currentLanguage = JarvisConfig.LANGUAGE_ENGLISH;
  String _selectedLanguage = JarvisConfig.LANGUAGE_ENGLISH;

  @override
  void initState() {
    super.initState();
    _initializeJarvis();
  }

  Future<void> _initializeJarvis() async {
    // Initialize speech services
    await _speechService.initialize();

    // Check backend connection
    final health = await ApiService.healthCheck();
    setState(() {
      _backendConnected = health['status'] == 'healthy';
    });

    if (_backendConnected) {
      print('✅ Backend connected!');
      _startWakeWordDetection();
    } else {
      print('❌ Cannot connect to backend at ${JarvisConfig.BACKEND_URL}');
      _updateResponse(
          'Sir, I cannot connect to the backend server. | सर, मैं बैकएंड सर्वर से कनेक्ट नहीं कर सकता।');
    }
  }

  void _startWakeWordDetection() {
    _speechService.startListening((recognizedWords) {
      setState(() {
        _userInput = recognizedWords;
        _currentLanguage = SpeechService.detectLanguage(recognizedWords);
      });

      // Check for any wake word
      bool wakeWordDetected = JarvisConfig.ALL_WAKE_WORDS
          .any((word) => recognizedWords.contains(word));

      if (wakeWordDetected && !_isJarvisActive) {
        _activateJarvis();
      } else if (_isJarvisActive && _userInput.isNotEmpty) {
        _processCommand(_userInput);
      }
    });
  }

  Future<void> _activateJarvis() async {
    setState(() => _isJarvisActive = true);

    String response = _currentLanguage == JarvisConfig.LANGUAGE_HINDI
        ? 'जी सर। मैं सुन रहा हूँ।'
        : 'Yes, Sir. I am listening.';

    _updateResponse(response);
    _speechService.setLanguage(_currentLanguage);
    await _speechService.speak(response);
    _startWakeWordDetection();
  }

  Future<void> _processCommand(String command) async {
    _speechService.stopListening();

    // Remove wake words
    String cleanCommand = command;
    for (String wakeWord in JarvisConfig.ALL_WAKE_WORDS) {
      cleanCommand = cleanCommand.replaceAll(wakeWord, '').trim();
    }

    if (cleanCommand.isEmpty) {
      _startWakeWordDetection();
      return;
    }

    String processingMsg = _currentLanguage == JarvisConfig.LANGUAGE_HINDI
        ? 'आपके अनुरोध को संसाधित कर रहा हूँ, सर...'
        : 'Processing your request, Sir...';

    _updateResponse(processingMsg);

    final response =
        await ApiService.query(cleanCommand, _currentLanguage);
    String answer = response['response'] ?? 'I could not process that, Sir.';

    _updateResponse(answer);
    _speechService.setLanguage(
        response['detected_language'] ?? _currentLanguage);
    await _speechService.speak(answer);

    // Resume listening after a brief delay
    Future.delayed(const Duration(seconds: 1), () {
      _startWakeWordDetection();
    });
  }

  void _updateResponse(String response) {
    setState(() {
      _jarvisResponse = response;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('🤖 Jarvis Assistant'),
        centerTitle: true,
        elevation: 0,
        actions: [
          Padding(
            padding: const EdgeInsets.all(8.0),
            child: PopupMenuButton<String>(
              onSelected: (String language) {
                setState(() {
                  _selectedLanguage = language;
                  _currentLanguage = language;
                });
                _speechService.setLanguage(language);

                String msg = language == JarvisConfig.LANGUAGE_HINDI
                    ? 'भाषा हिंदी में बदल दी गई है'
                    : 'Language changed to English';
                _updateResponse(msg);
              },
              itemBuilder: (BuildContext context) => <PopupMenuEntry<String>>[
                const PopupMenuItem<String>(
                  value: JarvisConfig.LANGUAGE_ENGLISH,
                  child: Text('🇬🇧 English'),
                ),
                const PopupMenuItem<String>(
                  value: JarvisConfig.LANGUAGE_HINDI,
                  child: Text('🇮🇳 हिंदी'),
                ),
              ],
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16.0),
                child: Center(
                  child: Text(
                    _selectedLanguage == JarvisConfig.LANGUAGE_HINDI
                        ? '🇮🇳 हिंदी'
                        : '🇬🇧 English',
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                ),
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(16.0),
            child: Center(
              child: Text(
                _backendConnected ? '✅ Connected' : '❌ Offline',
                style: TextStyle(
                  color: _backendConnected ? Colors.green : Colors.red,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
        ],
      ),
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [
              Colors.blue.shade900,
              Colors.blue.shade800,
            ],
          ),
        ),
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(20.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                // Status indicator
                Container(
                  width: 150,
                  height: 150,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: _isJarvisActive ? Colors.green : Colors.grey,
                    boxShadow: [
                      BoxShadow(
                        color: _isJarvisActive
                            ? Colors.green.withOpacity(0.5)
                            : Colors.grey.withOpacity(0.3),
                        blurRadius: 20,
                        spreadRadius: 5,
                      ),
                    ],
                  ),
                  child: Center(
                    child: Text(
                      _isListening ? '🎙️' : '🤖',
                      style: const TextStyle(fontSize: 60),
                    ),
                  ),
                ),
                const SizedBox(height: 30),
                // Language indicator
                Text(
                  'Language: ${_currentLanguage == JarvisConfig.LANGUAGE_HINDI ? 'हिंदी' : 'English'}',
                  style: const TextStyle(
                    fontSize: 14,
                    color: Colors.white70,
                  ),
                ),
                const SizedBox(height: 10),
                // User input display
                Text(
                  _userInput.isEmpty
                      ? (_selectedLanguage == JarvisConfig.LANGUAGE_HINDI
                          ? 'वेक वर्ड के लिए सुन रहा हूँ...'
                          : 'Listening for wake word...')
                      : _userInput,
                  style: const TextStyle(
                    fontSize: 16,
                    color: Colors.white70,
                    fontStyle: FontStyle.italic,
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 20),
                // Jarvis response
                Container(
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    color: Colors.black.withOpacity(0.3),
                    borderRadius: BorderRadius.circular(15),
                    border: Border.all(color: Colors.blue.shade400),
                  ),
                  child: Text(
                    _jarvisResponse,
                    style: const TextStyle(
                      fontSize: 18,
                      color: Colors.white,
                      height: 1.5,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),
                const SizedBox(height: 40),
                // Control buttons
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    ElevatedButton.icon(
                      onPressed: () async {
                        if (_isJarvisActive) {
                          setState(() => _isJarvisActive = false);
                          _speechService.stopListening();
                          String msg = _selectedLanguage ==
                                  JarvisConfig.LANGUAGE_HINDI
                              ? 'निष्क्रिय, सर।'
                              : 'Deactivated, Sir.';
                          _updateResponse(msg);
                        } else {
                          await _activateJarvis();
                        }
                      },
                      icon: Icon(_isJarvisActive ? Icons.stop : Icons.mic),
                      label: Text(_isJarvisActive ? 'Deactivate' : 'Activate'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor:
                            _isJarvisActive ? Colors.red : Colors.green,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 30,
                          vertical: 15,
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  void dispose() {
    _speechService.dispose();
    super.dispose();
  }
}
