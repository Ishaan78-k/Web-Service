import 'package:flutter/material.dart';
import 'api.dart';
import 'theme.dart';

class TimetableScreen extends StatefulWidget {
  const TimetableScreen({super.key});
  @override State<TimetableScreen> createState() => _TimetableScreenState();
}

class _TimetableScreenState extends State<TimetableScreen> {
  bool _loading = true;
  String? _error;
  Map _tomorrow = {};
  List _week = [];
  @override void initState() { super.initState(); _load(); }
  Future<void> _load() async {
    try {
      final t = await Api.I.get('/timetable/tomorrow') as Map;
      final w = await Api.I.get('/timetable') as List;
      if (mounted) setState(() { _tomorrow = t; _week = w; _loading = false; });
    } catch (e) { if (mounted) setState(() { _error = Api.I.err(e); _loading = false; }); }
  }
  Widget _row(Map x) => Card(margin: const EdgeInsets.only(bottom: 8), child: ListTile(leading: const Icon(Icons.schedule, color: kOrange), title: Text('${x['subject']} (${x['code']})', style: const TextStyle(fontWeight: FontWeight.w700)), subtitle: Text('${x['day']} · ${x['start_time']}–${x['end_time']}${x['room'] == '' ? '' : ' · Room ${x['room']}'}'), trailing: x['section'] == '' ? null : Text('${x['section']}')));
  @override Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator(color: kOrange));
    if (_error != null) return Center(child: Text(_error!));
    final tomorrow = (_tomorrow['classes'] as List? ?? []);
    return RefreshIndicator(onRefresh: _load, child: ListView(padding: const EdgeInsets.all(16), children: [
      const Text('Tomorrow', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
      Text('${_tomorrow['day'] ?? ''} · ${_tomorrow['date'] ?? ''}', style: const TextStyle(color: kGrey)),
      const SizedBox(height: 10),
      if (tomorrow.isEmpty) const Text('No classes scheduled.'),
      for (final x in tomorrow) _row(x as Map),
      const SizedBox(height: 18),
      const Text('Weekly timetable', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
      const SizedBox(height: 10),
      if (_week.isEmpty) const Text('No timetable entries.'),
      for (final x in _week) _row(x as Map),
    ]));
  }
}
