import 'package:flutter/material.dart';

import 'intervento_form_page.dart';

void main() {
  runApp(const CaiInterventoApp());
}

class CaiInterventoApp extends StatelessWidget {
  const CaiInterventoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'CAI Siena — Intervento',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF1B5E20)),
        useMaterial3: true,
      ),
      home: const InterventoFormPage(),
    );
  }
}