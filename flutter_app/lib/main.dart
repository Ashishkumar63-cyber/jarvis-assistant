import 'package:flutter/material.dart';
import 'services/speech_service.dart';
import 'services/api_service.dart';
import 'config.dart';

void main() => runApp(const JarvisApp());

class JarvisApp extends StatelessWidget {
  const JarvisApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        debugShowCheckedModeBanner: false,
        title: 'JARVIS',
        theme: ThemeData.dark(useMaterial3: true),
        home: const JarvisHome(),
      );
}

class JarvisHome extends StatefulWidget {
  const JarvisHome({super.key});
  @override
  State<JarvisHome> createState() => _JarvisHomeState();
}

class _JarvisHomeState extends State<JarvisHome> {
  final SpeechService _speech = SpeechService();
  bool active = false;
  bool listening = false;
  bool connected = false;
  String input = '';
  String response = 'Good evening, Sir.\nHow can I assist you?';
  String language = JarvisConfig.LANGUAGE_ENGLISH;

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    await _speech.initialize();
    final health = await ApiService.healthCheck();
    if (!mounted) return;
    setState(() => connected = health['status'] == 'healthy');
  }

  Future<void> _ask(String text) async {
    final command = text.trim();
    if (command.isEmpty) return;
    setState(() {
      active = true;
      listening = false;
      input = command;
      response = 'Processing, Sir...';
    });
    try {
      final result = await ApiService.query(command, language);
      final answer = result['response'] ?? 'I could not process that, Sir.';
      if (!mounted) return;
      setState(() => response = answer);
      await _speech.speak(answer);
    } catch (_) {
      if (!mounted) return;
      setState(() => response = 'Backend unavailable, Sir.');
    }
  }

  @override
  Widget build(BuildContext context) {
    final cyan = Colors.cyanAccent;
    return Scaffold(
      backgroundColor: const Color(0xFF02070B),
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 18, 20, 8),
              child: Row(
                children: [
                  Container(width: 10, height: 10, decoration: BoxDecoration(color: connected ? Colors.greenAccent : Colors.orangeAccent, shape: BoxShape.circle)),
                  const SizedBox(width: 10),
                  Text(connected ? 'JARVIS ONLINE' : 'JARVIS LOCAL', style: TextStyle(color: cyan, fontWeight: FontWeight.bold, letterSpacing: 2)),
                  const Spacer(),
                  IconButton(onPressed: () {}, icon: const Icon(Icons.settings_outlined)),
                ],
              ),
            ),
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                child: Column(
                  children: [
                    const SizedBox(height: 12),
                    Text('PERSONAL AI ASSISTANT', style: TextStyle(color: Colors.white54, letterSpacing: 4, fontSize: 11)),
                    const SizedBox(height: 28),
                    GestureDetector(
                      onTap: () => setState(() => listening = !listening),
                      child: AnimatedContainer(
                        duration: const Duration(milliseconds: 300),
                        width: 190, height: 190,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(color: cyan.withOpacity(active ? .9 : .45), width: 2),
                          boxShadow: [BoxShadow(color: cyan.withOpacity(active ? .22 : .08), blurRadius: 45, spreadRadius: 8)],
                          gradient: RadialGradient(colors: [cyan.withOpacity(.16), Colors.transparent]),
                        ),
                        child: Center(child: Container(width: 112, height: 112, decoration: BoxDecoration(shape: BoxShape.circle, color: const Color(0xFF06141A), border: Border.all(color: cyan, width: 2)), child: Icon(listening ? Icons.mic : Icons.memory, size: 48, color: cyan))),
                      ),
                    ),
                    const SizedBox(height: 24),
                    Text(listening ? 'LISTENING...' : (active ? 'ACTIVE' : 'STANDBY'), style: TextStyle(color: cyan, fontWeight: FontWeight.bold, letterSpacing: 3)),
                    const SizedBox(height: 30),
                    _panel('YOU', input.isEmpty ? 'Say “Jarvis” or type a command…' : input),
                    const SizedBox(height: 12),
                    _panel('JARVIS', response),
                    const SizedBox(height: 20),
                    Row(children: [
                      Expanded(child: _action(Icons.mic_none, 'VOICE', () => setState(() => listening = !listening))),
                      const SizedBox(width: 10),
                      Expanded(child: _action(Icons.language, language == JarvisConfig.LANGUAGE_ENGLISH ? 'ENGLISH' : 'हिंदी', () => setState(() => language = language == JarvisConfig.LANGUAGE_ENGLISH ? JarvisConfig.LANGUAGE_HINDI : JarvisConfig.LANGUAGE_ENGLISH))),
                    ]),
                    const SizedBox(height: 12),
                    TextField(
                      onSubmitted: _ask,
                      style: const TextStyle(color: Colors.white),
                      decoration: InputDecoration(hintText: 'Type a command...', hintStyle: const TextStyle(color: Colors.white30), prefixIcon: Icon(Icons.chat_bubble_outline, color: cyan), filled: true, fillColor: const Color(0xFF071016), border: OutlineInputBorder(borderRadius: BorderRadius.circular(18), borderSide: BorderSide(color: cyan.withOpacity(.18))), enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(18), borderSide: BorderSide(color: cyan.withOpacity(.18)))),
                    ),
                  ],
                ),
              ),
            ),
            Padding(padding: const EdgeInsets.only(bottom: 12), child: Text('PRIVATE • PERMISSION BASED • BILINGUAL', style: TextStyle(color: Colors.white24, fontSize: 9, letterSpacing: 2))),
          ],
        ),
      ),
    );
  }

  Widget _panel(String title, String text) => Container(width: double.infinity, padding: const EdgeInsets.all(16), decoration: BoxDecoration(color: const Color(0xFF071016), borderRadius: BorderRadius.circular(18), border: Border.all(color: Colors.cyanAccent.withOpacity(.12))), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(title, style: const TextStyle(color: Colors.cyanAccent, fontSize: 10, letterSpacing: 2, fontWeight: FontWeight.bold)), const SizedBox(height: 8), Text(text, style: const TextStyle(color: Colors.white, height: 1.4))]));

  Widget _action(IconData icon, String label, VoidCallback onTap) => InkWell(onTap: onTap, borderRadius: BorderRadius.circular(16), child: Container(padding: const EdgeInsets.symmetric(vertical: 14), decoration: BoxDecoration(color: const Color(0xFF071016), borderRadius: BorderRadius.circular(16), border: Border.all(color: Colors.cyanAccent.withOpacity(.12))), child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [Icon(icon, color: Colors.cyanAccent, size: 18), const SizedBox(width: 8), Text(label, style: const TextStyle(fontSize: 10, letterSpacing: 1.5, fontWeight: FontWeight.bold))])));
}
