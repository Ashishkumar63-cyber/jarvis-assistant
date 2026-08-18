import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:speech_to_text/speech_to_text.dart' as stt;

void main() => runApp(const JarvisApp());

class JarvisApp extends StatelessWidget {
  const JarvisApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        debugShowCheckedModeBanner: false,
        title: 'JARVIS',
        theme: ThemeData(
          brightness: Brightness.dark,
          useMaterial3: true,
          scaffoldBackgroundColor: const Color(0xFF050912),
        ),
        home: const JarvisHome(),
      );
}

class JarvisHome extends StatefulWidget {
  const JarvisHome({super.key});
  @override
  State<JarvisHome> createState() => _JarvisHomeState();
}

class _JarvisHomeState extends State<JarvisHome>
    with SingleTickerProviderStateMixin {
  final stt.SpeechToText speech = stt.SpeechToText();
  final FlutterTts tts = FlutterTts();
  final TextEditingController input = TextEditingController();
  late final AnimationController pulse;
  SharedPreferences? prefs;

  bool listening = false;
  bool online = false;
  bool autoSpeak = true;
  bool privacyMode = true;
  String lang = 'en';
  String response = 'Ready, Sir. Say “Jarvis” or type a command.';
  String transcript = '';
  String backendUrl = 'http://10.0.2.2:8000';
  int interactions = 0;
  final List<Map<String, String>> history = [];

  @override
  void initState() {
    super.initState();
    pulse = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..repeat(reverse: true);
    _init();
  }

  Future<void> _init() async {
    prefs = await SharedPreferences.getInstance();
    backendUrl = prefs?.getString('backend_url') ?? backendUrl;
    autoSpeak = prefs?.getBool('auto_speak') ?? true;
    privacyMode = prefs?.getBool('privacy_mode') ?? true;
    interactions = prefs?.getInt('interactions') ?? 0;
    await tts.setSpeechRate(.48);
    await _health();
    await speech.initialize(onStatus: (status) {
      if (mounted) setState(() => listening = status == 'listening');
    });
    if (mounted) setState(() {});
  }

  Future<void> _health() async {
    try {
      final r = await http
          .get(Uri.parse('$backendUrl/health'))
          .timeout(const Duration(seconds: 3));
      if (mounted) setState(() => online = r.statusCode == 200);
    } catch (_) {
      if (mounted) setState(() => online = false);
    }
  }

  String detect(String text) =>
      RegExp(r'[\u0900-\u097F]').hasMatch(text) ? 'hi' : 'en';

  Future<void> _listen() async {
    if (listening) {
      await speech.stop();
      return;
    }
    if (!speech.isAvailable) await speech.initialize();
    await speech.listen(
      localeId: lang == 'hi' ? 'hi_IN' : 'en_IN',
      onResult: (result) {
        if (mounted) setState(() => transcript = result.recognizedWords);
        if (result.finalResult && result.recognizedWords.trim().isNotEmpty) {
          _send(result.recognizedWords);
        }
      },
    );
  }

  Future<void> _send(String text) async {
    final clean = text
        .replaceAll(RegExp(r'(?i)\b(jarvis|जरविस)\b'), '')
        .trim();
    if (clean.isEmpty) {
      _say(lang == 'hi' ? 'जी सर, मैं सुन रहा हूँ।' : 'Yes, Sir. I am listening.');
      return;
    }
    final detected = detect(clean);
    if (mounted) {
      setState(() {
        transcript = clean;
        lang = detected;
        response = 'Processing...';
      });
    }

    final local = _localCommand(clean);
    if (local != null) {
      _finish(clean, local);
      return;
    }

    try {
      final r = await http
          .post(
            Uri.parse('$backendUrl/query'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({
              'user_input': clean,
              'language': detected,
              'search_enabled': true,
              'include_web_results': true,
            }),
          )
          .timeout(const Duration(seconds: 25));
      final data = jsonDecode(r.body) as Map<String, dynamic>;
      final answer =
          (data['response'] ?? 'I could not process that, Sir.').toString();
      _finish(clean, answer);
      if (mounted) setState(() => online = true);
    } catch (_) {
      if (mounted) setState(() => online = false);
      _finish(clean,
          'The AI backend is offline, Sir. Local JARVIS is still ready.');
    }
  }

  String? _localCommand(String query) {
    final x = query.toLowerCase();
    if (x == 'hello' || x.contains('who are you')) {
      return 'I am JARVIS, your bilingual personal assistant. I can chat, use approved memory, search through the backend and speak replies.';
    }
    if (x.contains('privacy')) {
      return 'Privacy mode is ${privacyMode ? 'on' : 'off'}. JARVIS only uses data and permissions you explicitly enable.';
    }
    if (x.contains('status')) {
      return online
          ? 'All systems are online, Sir.'
          : 'The AI backend is offline, but local services are running.';
    }
    return null;
  }

  void _finish(String query, String answer) {
    if (mounted) {
      setState(() {
        response = answer;
        history.add({'q': query, 'a': answer});
        interactions++;
      });
    }
    prefs?.setInt('interactions', interactions);
    if (autoSpeak) _say(answer);
  }

  Future<void> _say(String text) async {
    await tts.setLanguage(lang == 'hi' ? 'hi-IN' : 'en-IN');
    await tts.speak(text);
  }

  Future<void> _settings() async {
    final controller = TextEditingController(text: backendUrl);
    if (!mounted) return;
    await showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF0B1220),
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setSheet) => Padding(
          padding: EdgeInsets.only(
            left: 20,
            right: 20,
            top: 20,
            bottom: MediaQuery.of(ctx).viewInsets.bottom + 20,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('JARVIS Settings',
                  style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
              const SizedBox(height: 16),
              TextField(
                controller: controller,
                decoration: const InputDecoration(
                  labelText: 'Backend URL',
                  border: OutlineInputBorder(),
                ),
              ),
              SwitchListTile(
                title: const Text('Auto speak replies'),
                value: autoSpeak,
                onChanged: (value) => setSheet(() => autoSpeak = value),
              ),
              SwitchListTile(
                title: const Text('Privacy mode'),
                subtitle: const Text(
                    'No device-wide scanning; only explicit app data'),
                value: privacyMode,
                onChanged: (value) => setSheet(() => privacyMode = value),
              ),
              FilledButton(
                onPressed: () async {
                  backendUrl = controller.text.trim().replaceAll(RegExp(r'/$'), '');
                  await prefs?.setString('backend_url', backendUrl);
                  await prefs?.setBool('auto_speak', autoSpeak);
                  await prefs?.setBool('privacy_mode', privacyMode);
                  await _health();
                  if (ctx.mounted) Navigator.pop(ctx);
                },
                child: const Text('Save & Test'),
              ),
            ],
          ),
        ),
      ),
    );
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    pulse.dispose();
    speech.stop();
    tts.stop();
    input.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(
          title: const Text('J A R V I S',
              style: TextStyle(letterSpacing: 4, fontWeight: FontWeight.w700)),
          actions: [
            TextButton(
              onPressed: () => setState(() => lang = lang == 'en' ? 'hi' : 'en'),
              child: Text(lang == 'en' ? 'हिंदी' : 'EN'),
            ),
            IconButton(onPressed: _settings, icon: const Icon(Icons.tune)),
          ],
        ),
        body: SafeArea(
          child: Column(
            children: [
              const SizedBox(height: 8),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  _pill(online, 'AI ONLINE'),
                  const SizedBox(width: 8),
                  _pill(true, 'MEMORY $interactions'),
                ],
              ),
              Expanded(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(18),
                  child: Column(
                    children: [
                      const SizedBox(height: 15),
                      AnimatedBuilder(
                        animation: pulse,
                        builder: (_, __) => Container(
                          width: 180 + 12 * pulse.value,
                          height: 180 + 12 * pulse.value,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(
                                color: Colors.cyanAccent.withOpacity(.55),
                                width: 2),
                            boxShadow: [
                              BoxShadow(
                                color: Colors.cyanAccent.withOpacity(.16),
                                blurRadius: 35 + 20 * pulse.value,
                                spreadRadius: 8,
                              )
                            ],
                          ),
                          child: Center(
                            child: Container(
                              width: 130,
                              height: 130,
                              decoration: const BoxDecoration(
                                shape: BoxShape.circle,
                                gradient: RadialGradient(
                                  colors: [
                                    Color(0xFF36D7FF),
                                    Color(0xFF102C45),
                                    Color(0xFF07101C)
                                  ],
                                ),
                              ),
                              child: Icon(
                                listening ? Icons.mic : Icons.memory,
                                color: Colors.white,
                                size: 54,
                              ),
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(height: 25),
                      Text(listening ? 'LISTENING…' : 'SYSTEM READY',
                          style: const TextStyle(
                              color: Colors.cyanAccent,
                              letterSpacing: 2,
                              fontWeight: FontWeight.bold)),
                      const SizedBox(height: 16),
                      if (transcript.isNotEmpty) _panel('YOU', transcript),
                      const SizedBox(height: 12),
                      _panel('JARVIS', response),
                      const SizedBox(height: 18),
                      if (history.isNotEmpty)
                        const Align(
                          alignment: Alignment.centerLeft,
                          child: Text('RECENT MEMORY',
                              style: TextStyle(
                                  color: Colors.white54, letterSpacing: 2)),
                        ),
                      ...history.reversed.take(4).map(
                            (item) => ListTile(
                              dense: true,
                              title: Text(item['q']!,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis),
                              subtitle: Text(item['a']!,
                                  maxLines: 2,
                                  overflow: TextOverflow.ellipsis),
                            ),
                          ),
                    ],
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 4, 16, 12),
                child: Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: input,
                        onSubmitted: (value) {
                          if (value.trim().isNotEmpty) {
                            _send(value);
                            input.clear();
                          }
                        },
                        decoration: InputDecoration(
                          hintText: lang == 'hi' ? 'सर, कुछ पूछिए…' : 'Ask JARVIS…',
                          filled: true,
                          fillColor: const Color(0xFF0D1625),
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(18),
                            borderSide: BorderSide.none,
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    FloatingActionButton(
                      onPressed: _listen,
                      backgroundColor:
                          listening ? Colors.redAccent : Colors.cyan,
                      foregroundColor: Colors.black,
                      child: Icon(listening ? Icons.stop : Icons.mic),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      );

  Widget _pill(bool ok, String text) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
        decoration: BoxDecoration(
          color: const Color(0xFF0C1726),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(
              color: ok
                  ? Colors.cyanAccent.withOpacity(.3)
                  : Colors.redAccent.withOpacity(.4)),
        ),
        child: Text('${ok ? '●' : '○'} $text',
            style: TextStyle(
                fontSize: 11,
                color: ok ? Colors.cyanAccent : Colors.redAccent)),
      );

  Widget _panel(String title, String text) => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: const Color(0xFF0B1320),
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: Colors.white10),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title,
                style: const TextStyle(
                    color: Colors.cyanAccent, fontSize: 11, letterSpacing: 2)),
            const SizedBox(height: 8),
            Text(text,
                style: const TextStyle(fontSize: 15, height: 1.45)),
          ],
        ),
      );
}
