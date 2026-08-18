import 'package:flutter/material.dart';
import 'package:speech_to_text/speech_to_text.dart' as stt;
import 'package:flutter_tts/flutter_tts.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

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
  final stt.SpeechToText _speechToText = stt.SpeechToText();
  final FlutterTts _tts = FlutterTts();
  bool _isListening = false;
  bool _jarvisActive = false;
  String _userInput = '';
  String _jarvisResponse = 'Say "Jarvis" to activate me, Sir.';
  final String _backendUrl = 'http://10.0.2.2:8000'; // Android emulator
  // For physical device, use your computer's IP: http://192.168.x.x:8000

  @override
  void initState() {
    super.initState();
    _initializeSpeech();
    _initializeTTS();
  }

  void _initializeSpeech() async {
    bool available = await _speechToText.initialize(
      onError: (error) {
        print('Speech recognition error: $error');
        _updateResponse('Speech recognition unavailable, Sir.');
      },
      onStatus: (status) => print('Speech status: $status'),
    );
    if (available) {
      print('Speech recognition initialized');
    }
  }

  void _initializeTTS() async {
    await _tts.setLanguage("en-US");
    await _tts.setPitch(1.0);
    await _tts.setSpeechRate(0.5);
  }

  void _startListening() async {
    if (!_isListening) {
      bool available = await _speechToText.initialize();
      if (available) {
        setState(() => _isListening = true);
        _speechToText.listen(
          onResult: (result) {
            setState(() {
              _userInput = result.recognizedWords.toLowerCase();
            });

            // Check for wake word
            if (_userInput.contains('jarvis') && !_jarvisActive) {
              _activateJarvis();
            }
            // If already active, listen for command
            else if (_jarvisActive && result.finalResult) {
              _processCommand(_userInput);
            }
          },
        );
      }
    }
  }

  void _stopListening() {
    _speechToText.stop();
    setState(() => _isListening = false);
  }

  void _activateJarvis() async {
    setState(() => _jarvisActive = true);
    _updateResponse('Yes, Sir. I am listening.');
    await _speak('Yes, Sir. I am listening.');
  }

  void _processCommand(String command) async {
    print('Processing command: $command');
    _stopListening();

    // Remove "jarvis" from command if present
    String cleanCommand = command.replaceAll('jarvis', '').trim();

    try {
      final response = await http.post(
        Uri.parse('$_backendUrl/query'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'user_input': cleanCommand, 'action_type': 'query'}),
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        String answer = data['response'] ?? 'I could not understand that, Sir.';
        _updateResponse(answer);
        await _speak(answer);
      } else {
        _updateResponse('Error connecting to backend, Sir.');
      }
    } catch (e) {
      print('Error: $e');
      _updateResponse('Connection error, Sir. Is the backend running?');
    }

    // Resume listening
    Future.delayed(const Duration(seconds: 2), () {
      _startListening();
    });
  }

  void _updateResponse(String response) {
    setState(() {
      _jarvisResponse = response;
    });
  }

  Future<void> _speak(String text) async {
    await _tts.speak(text);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('🤖 Jarvis Assistant'),
        centerTitle: true,
        elevation: 0,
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
                    color: _jarvisActive ? Colors.green : Colors.grey,
                    boxShadow: [
                      BoxShadow(
                        color: _jarvisActive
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
                // User input display
                Text(
                  _userInput.isEmpty ? 'Listening for wake word...' : _userInput,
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
                      onPressed: _jarvisActive ? _stopListening : _startListening,
                      icon: Icon(_jarvisActive ? Icons.stop : Icons.mic),
                      label: Text(_jarvisActive ? 'Stop' : 'Start'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: _jarvisActive ? Colors.red : Colors.green,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 30,
                          vertical: 15,
                        ),
                      ),
                    ),
                    const SizedBox(width: 20),
                    ElevatedButton.icon(
                      onPressed: () {
                        setState(() => _jarvisActive = false);
                        _stopListening();
                        _updateResponse('Deactivated, Sir.');
                      },
                      icon: const Icon(Icons.power_settings_new),
                      label: const Text('Reset'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.orange,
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
    _speechToText.stop();
    _tts.stop();
    super.dispose();
  }
}
