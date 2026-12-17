import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';

const String kAppsScriptUrl =
    'https://script.google.com/macros/s/AKfycbxa5aWPG76qy2uUMiQrASLhpxWHKZyje_QdiPchq7iXNDveEmwToXHAO59bg9RHXTKbYA/exec';

class CaiTheme {
  // Palette estratta dal CSS della pagina CAI
  static const Color bluScuro = Color(0xFF002D65);
  static const Color bluElettrico = Color(0xFF0E60C6);
  static const Color bluGrigio = Color(0xFF87A9D5);
  static const Color azzurroChiaro = Color(0xFFEEF1F9);
  static const Color azzurro = Color(0xFFECF2FE);
  static const Color grigioChiaro = Color(0xFFEBEBEC);
  static const Color grigioMedio = Color(0xFFC1C1C1);
  static const Color grigioScuro = Color(0xFF5E6069);
  static const Color baseWhite = Color(0xFFFFFFFF);

  static ThemeData get themeData {
    final colorScheme = ColorScheme.fromSeed(
      seedColor: bluElettrico,
      primary: bluElettrico,
      onPrimary: baseWhite,
      secondary: bluScuro,
      onSecondary: baseWhite,
      surface: baseWhite,
      onSurface: bluScuro,
      brightness: Brightness.light,
    );

    return ThemeData(
      useMaterial3: true,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: azzurroChiaro,
      appBarTheme: const AppBarTheme(
        backgroundColor: bluScuro,
        foregroundColor: baseWhite,
        elevation: 0,
        centerTitle: false,
        titleTextStyle: TextStyle(
          color: baseWhite,
          fontSize: 19,
          fontWeight: FontWeight.w700,
          letterSpacing: 0.2,
        ),
      ),
      cardTheme: CardThemeData(
        color: baseWhite,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(10),
          side: const BorderSide(color: grigioChiaro),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: azzurro,
        labelStyle: const TextStyle(color: grigioScuro, fontWeight: FontWeight.w500),
        hintStyle: const TextStyle(color: grigioScuro),
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: grigioMedio),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: grigioMedio),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(8),
          borderSide: const BorderSide(color: bluElettrico, width: 1.8),
        ),
      ),
      elevatedButtonTheme: ElevatedButtonThemeData(
        style: ElevatedButton.styleFrom(
          backgroundColor: bluElettrico,
          foregroundColor: baseWhite,
          elevation: 0,
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
          textStyle: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: bluScuro,
          side: const BorderSide(color: bluScuro),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
          textStyle: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
        ),
      ),
      chipTheme: ChipThemeData(
        backgroundColor: azzurro,
        side: const BorderSide(color: bluGrigio),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
        labelStyle: const TextStyle(color: bluScuro, fontSize: 12.5),
      ),
      dividerTheme: const DividerThemeData(color: grigioChiaro, thickness: 1),
    );
  }
}

class AttachmentItem {
  final String filename;
  final String mimeType;
  final List<int> bytes;

  AttachmentItem({
    required this.filename,
    required this.mimeType,
    required this.bytes,
  });

  Map<String, String> toPayload() => {
        'filename': filename,
        'mime_type': mimeType,
        'content_base64': base64Encode(bytes),
      };
}

class InterventoFormPage extends StatefulWidget {
  const InterventoFormPage({super.key});

  @override
  State<InterventoFormPage> createState() => _InterventoFormPageState();
}

class _InterventoFormPageState extends State<InterventoFormPage> {
  final _formKey = GlobalKey<FormState>();
  final _picker = ImagePicker();

  final _cfCtrl = TextEditingController();
  final _sentieroCtrl = TextEditingController();
  final _trattoCtrl = TextEditingController();
  final _descStraordCtrl = TextEditingController();
  final _altroLavoroCtrl = TextEditingController();
  final _motiviCtrl = TextEditingController();
  final _daEffettuareCtrl = TextEditingController();
  final _kmCtrl = TextEditingController(text: '0');
  final _noteCtrl = TextEditingController();

  DateTime _dataIntervento = DateTime.now();
  String _tipoIntervento = 'Ordinario';
  String _statoAttuale = 'Percorribile senza problemi';

  final List<String> _opzioniLavori = const [
    'Sfalsamento / decespugliamento vegetazione',
    'Rimozione alberi caduti',
    'Rifacimento / rinfresco segnavia',
    'Ripristino paleria / cartellonistica',
    'Sistemazione fondo / drenaggio',
    'Altro',
  ];
  final Set<String> _lavoriScelti = {};

  final List<String> _opzioniStato = const [
    'Percorribile senza problemi',
    'Percorribile con attenzione',
    'Parzialmente percorribile',
    'Non percorribile / chiuso',
  ];

  final List<AttachmentItem> _fotoFiles = [];
  final List<AttachmentItem> _speseFiles = [];
  bool _isSending = false;

  @override
  void dispose() {
    _cfCtrl.dispose();
    _sentieroCtrl.dispose();
    _trattoCtrl.dispose();
    _descStraordCtrl.dispose();
    _altroLavoroCtrl.dispose();
    _motiviCtrl.dispose();
    _daEffettuareCtrl.dispose();
    _kmCtrl.dispose();
    _noteCtrl.dispose();
    super.dispose();
  }

  Future<void> _captureFromCamera() async {
    final XFile? shot = await _picker.pickImage(source: ImageSource.camera);
    if (shot == null) return;
    final bytes = await shot.readAsBytes();
    setState(() {
      _fotoFiles.add(
        AttachmentItem(
          filename: shot.name,
          mimeType: 'image/jpeg',
          bytes: bytes,
        ),
      );
    });
  }

  Future<void> _pickFromGallery() async {
    final List<XFile> picked = await _picker.pickMultiImage();
    if (picked.isEmpty) return;

    final List<AttachmentItem> loaded = [];
    for (final file in picked) {
      final bytes = await file.readAsBytes();
      final lower = file.name.toLowerCase();
      final mime = lower.endsWith('.png') ? 'image/png' : 'image/jpeg';
      loaded.add(
        AttachmentItem(
          filename: file.name,
          mimeType: mime,
          bytes: bytes,
        ),
      );
    }

    setState(() {
      _fotoFiles.addAll(loaded);
    });
  }

  Future<void> _pickSpeseFromGallery() async {
    final List<XFile> picked = await _picker.pickMultiImage();
    if (picked.isEmpty) return;

    final List<AttachmentItem> loaded = [];
    for (final file in picked) {
      final bytes = await file.readAsBytes();
      final lower = file.name.toLowerCase();
      final mime = lower.endsWith('.png') ? 'image/png' : 'image/jpeg';
      loaded.add(
        AttachmentItem(
          filename: file.name,
          mimeType: mime,
          bytes: bytes,
        ),
      );
    }

    setState(() {
      _speseFiles.addAll(loaded);
    });
  }

  Future _postToAppsScript(
    Map<String, dynamic> payload,
  ) async {
    final uri = Uri.parse(kAppsScriptUrl);
    final resp = await http.post(
      uri,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(payload),
    );

    if (resp.statusCode == 302 || resp.statusCode == 303) {
      final location = resp.headers['location'];
      if (location != null && location.isNotEmpty) {
        final followResp = await http.get(Uri.parse(location));
        if (followResp.statusCode >= 200 && followResp.statusCode < 300) {
          return jsonDecode(followResp.body) as Map<String, dynamic>;
        }
        throw Exception('Errore HTTP redirect: ${followResp.statusCode}');
      }
    }

    if (resp.statusCode >= 200 && resp.statusCode < 300) {
      return jsonDecode(resp.body) as Map<String, dynamic>;
    }
    throw Exception('Errore HTTP: ${resp.statusCode}');
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;

    if (_lavoriScelti.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Seleziona almeno un intervento effettuato.')),
      );
      return;
    }

    if (_tipoIntervento == 'Straordinario' &&
        _descStraordCtrl.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Per un intervento straordinario la descrizione è obbligatoria.',
          ),
        ),
      );
      return;
    }

    final lavoriList = _lavoriScelti.where((e) => e != 'Altro').toList();
    if (_lavoriScelti.contains('Altro') &&
        _altroLavoroCtrl.text.trim().isNotEmpty) {
      lavoriList.add('Altro: ${_altroLavoroCtrl.text.trim()}');
    }

    final dataIso =
        '${_dataIntervento.year.toString().padLeft(4, '0')}-${_dataIntervento.month.toString().padLeft(2, '0')}-${_dataIntervento.day.toString().padLeft(2, '0')}';

    final payload = {
      'action': 'create_intervento',
      'data': {
        'cf': _cfCtrl.text.trim().toUpperCase(),
        'numero_sentiero': _sentieroCtrl.text.trim(),
        'tratto': _trattoCtrl.text.trim(),
        'tipo_intervento': _tipoIntervento,
        'descrizione_straordinario': _descStraordCtrl.text.trim(),
        'data_intervento': dataIso,
        'intervento_effettuato': lavoriList.join('; '),
        'stato_attuale': _statoAttuale,
        'foto_files': _fotoFiles.map((f) => f.toPayload()).toList(),
        'motivi_non_percorribilita': _motiviCtrl.text.trim(),
        'interventi_da_effettuare': _daEffettuareCtrl.text.trim(),
        'km_auto': double.tryParse(_kmCtrl.text.replaceAll(',', '.')) ?? 0.0,
        'spese_files': _speseFiles.map((f) => f.toPayload()).toList(),
        'note': _noteCtrl.text.trim(),
      },
    };

    setState(() => _isSending = true);
    try {
      final res = await _postToAppsScript(payload);
      if (res['ok'] == true) {
        if (!mounted) return;
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Intervento salvato (${res['timestamp'] ?? 'ok'})'),
            backgroundColor: Colors.green.shade700,
          ),
        );
        _resetForm();
      } else {
        throw Exception(res['error'] ?? 'Errore sconosciuto dal server');
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Errore invio: $e'),
          backgroundColor: CaiTheme.bluScuro,
        ),
      );
    } finally {
      if (mounted) setState(() => _isSending = false);
    }
  }

  void _resetForm() {
    _formKey.currentState?.reset();
    _cfCtrl.clear();
    _sentieroCtrl.clear();
    _trattoCtrl.clear();
    _descStraordCtrl.clear();
    _altroLavoroCtrl.clear();
    _motiviCtrl.clear();
    _daEffettuareCtrl.clear();
    _kmCtrl.text = '0';
    _noteCtrl.clear();
    setState(() {
      _dataIntervento = DateTime.now();
      _tipoIntervento = 'Ordinario';
      _statoAttuale = 'Percorribile senza problemi';
      _lavoriScelti.clear();
      _fotoFiles.clear();
      _speseFiles.clear();
    });
  }

  Widget _sectionHeader({
    required IconData icon,
    required String title,
    String? subtitle,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Container(
              width: 4,
              height: 18,
              decoration: BoxDecoration(
                color: CaiTheme.bluElettrico,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            const SizedBox(width: 8),
            Icon(icon, size: 19, color: CaiTheme.bluScuro),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                title,
                style: const TextStyle(
                  fontSize: 15.5,
                  fontWeight: FontWeight.w700,
                  color: CaiTheme.bluScuro,
                ),
              ),
            ),
          ],
        ),
        if (subtitle != null) ...[
          const SizedBox(height: 4),
          Padding(
            padding: const EdgeInsets.only(left: 12),
            child: Text(
              subtitle,
              style: const TextStyle(fontSize: 12.5, color: CaiTheme.grigioScuro),
            ),
          ),
        ],
        const SizedBox(height: 12),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final dataFormatted =
        '${_dataIntervento.day.toString().padLeft(2, '0')}/${_dataIntervento.month.toString().padLeft(2, '0')}/${_dataIntervento.year}';

    return Theme(
      data: CaiTheme.themeData,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Report Intervento Sentieri'),
          bottom: PreferredSize(
            preferredSize: const Size.fromHeight(3),
            child: Container(height: 3, color: CaiTheme.bluElettrico),
          ),
        ),
        body: Form(
          key: _formKey,
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 820),
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
Container(
                    decoration: BoxDecoration(
                      color: CaiTheme.azzurro,
                      border: const Border(
                        left: BorderSide(color: CaiTheme.bluElettrico, width: 4),
                        top: BorderSide(color: CaiTheme.grigioChiaro),
                        right: BorderSide(color: CaiTheme.grigioChiaro),
                        bottom: BorderSide(color: CaiTheme.grigioChiaro),
                      ),
                    ),
                    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                    child: const Row(
                      children: [
                        Icon(Icons.terrain, color: CaiTheme.bluScuro),
                        SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            'Club Alpino Italiano • Scheda di rilevazione e manutenzione sentieri',
                            style: TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.w600,
                              color: CaiTheme.bluScuro,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),                  const SizedBox(height: 14),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _sectionHeader(
                            icon: Icons.badge_outlined,
                            title: 'Identificazione e tracciato',
                          ),
                          TextFormField(
                            controller: _cfCtrl,
                            textCapitalization: TextCapitalization.characters,
                            decoration: const InputDecoration(
                              labelText: 'Codice Fiscale operatore *',
                              prefixIcon: Icon(Icons.person_outline),
                            ),
                            validator: (v) => (v == null || v.trim().isEmpty)
                                ? 'Campo obbligatorio'
                                : null,
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _sentieroCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Numero del sentiero *',
                              hintText: 'es. 100C',
                              prefixIcon: Icon(Icons.route),
                            ),
                            validator: (v) => (v == null || v.trim().isEmpty)
                                ? 'Campo obbligatorio'
                                : null,
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _trattoCtrl,
                            decoration: const InputDecoration(
                              labelText: 'Tratto oggetto di manutenzione *',
                              prefixIcon: Icon(Icons.alt_route),
                            ),
                            validator: (v) => (v == null || v.trim().isEmpty)
                                ? 'Campo obbligatorio'
                                : null,
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _sectionHeader(
                            icon: Icons.event_note,
                            title: 'Tipologia e data intervento',
                          ),
                          const Text(
                            'Tipo intervento *',
                            style: TextStyle(
                              fontWeight: FontWeight.w600,
                              color: CaiTheme.bluScuro,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Row(
                            children: ['Ordinario', 'Straordinario'].map((tipo) {
                              return Expanded(
                                child: RadioListTile<String>(
                                  title: Text(tipo),
                                  value: tipo,
                                  groupValue: _tipoIntervento,
                                  activeColor: CaiTheme.bluElettrico,
                                  onChanged: (v) =>
                                      setState(() => _tipoIntervento = v!),
                                  contentPadding: EdgeInsets.zero,
                                  dense: true,
                                ),
                              );
                            }).toList(),
                          ),
                          if (_tipoIntervento == 'Straordinario') ...[
                            const SizedBox(height: 8),
                            TextFormField(
                              controller: _descStraordCtrl,
                              maxLines: 3,
                              decoration: const InputDecoration(
                                labelText:
                                    'Descrizione intervento straordinario *',
                              ),
                            ),
                          ],
                          const SizedBox(height: 8),
                          const Divider(),
                          ListTile(
                            contentPadding: EdgeInsets.zero,
                            leading: const Icon(
                              Icons.calendar_today,
                              color: CaiTheme.bluScuro,
                            ),
                            title: const Text(
                              'Data intervento',
                              style: TextStyle(
                                fontSize: 12.5,
                                color: CaiTheme.grigioScuro,
                              ),
                            ),
                            subtitle: Text(
                              dataFormatted,
                              style: const TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w700,
                                color: CaiTheme.bluScuro,
                              ),
                            ),
                            trailing: const Icon(Icons.edit_calendar_outlined),
                            onTap: () async {
                              final picked = await showDatePicker(
                                context: context,
                                initialDate: _dataIntervento,
                                firstDate: DateTime(2020),
                                lastDate: DateTime(2100),
                              );
                              if (picked != null) {
                                setState(() => _dataIntervento = picked);
                              }
                            },
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _sectionHeader(
                            icon: Icons.handyman_outlined,
                            title: 'Lavori effettuati e percorribilità',
                          ),
                          const Text(
                            'Intervento effettuato *',
                            style: TextStyle(
                              fontWeight: FontWeight.w600,
                              color: CaiTheme.bluScuro,
                            ),
                          ),
                          const SizedBox(height: 4),
                          ..._opzioniLavori.map((lavoro) {
                            return CheckboxListTile(
                              contentPadding: EdgeInsets.zero,
                              dense: true,
                              activeColor: CaiTheme.bluElettrico,
                              title: Text(lavoro),
                              value: _lavoriScelti.contains(lavoro),
                              onChanged: (checked) {
                                setState(() {
                                  if (checked == true) {
                                    _lavoriScelti.add(lavoro);
                                  } else {
                                    _lavoriScelti.remove(lavoro);
                                  }
                                });
                              },
                            );
                          }),
                          if (_lavoriScelti.contains('Altro')) ...[
                            const SizedBox(height: 8),
                            TextFormField(
                              controller: _altroLavoroCtrl,
                              decoration: const InputDecoration(
                                labelText: 'Specifica altro intervento',
                              ),
                            ),
                          ],
                          const SizedBox(height: 12),
                          DropdownButtonFormField<String>(
                            value: _statoAttuale,
                            decoration: const InputDecoration(
                              labelText: 'Stato attuale del tratto *',
                              prefixIcon: Icon(Icons.flag_outlined),
                            ),
                            items: _opzioniStato
                                .map(
                                  (s) => DropdownMenuItem(
                                    value: s,
                                    child: Text(s),
                                  ),
                                )
                                .toList(),
                            onChanged: (v) =>
                                setState(() => _statoAttuale = v!),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _sectionHeader(
                            icon: Icons.photo_camera_outlined,
                            title: 'Foto intervento',
                            subtitle:
                                'Scatto sul momento o selezione da galleria a posteriori',
                          ),
                          Wrap(
                            spacing: 8,
                            runSpacing: 8,
                            children: [
                              ElevatedButton.icon(
                                onPressed: _captureFromCamera,
                                icon: const Icon(Icons.camera_alt),
                                label: const Text('Fotocamera ora'),
                              ),
                              OutlinedButton.icon(
                                onPressed: _pickFromGallery,
                                icon: const Icon(Icons.photo_library),
                                label: const Text('Scegli da galleria'),
                              ),
                            ],
                          ),
                          if (_fotoFiles.isNotEmpty) ...[
                            const SizedBox(height: 10),
                            Wrap(
                              spacing: 8,
                              runSpacing: 8,
                              children: List.generate(_fotoFiles.length, (i) {
                                return Chip(
                                  avatar: const Icon(
                                    Icons.image_outlined,
                                    size: 16,
                                    color: CaiTheme.bluScuro,
                                  ),
                                  label: Text(_fotoFiles[i].filename),
                                  onDeleted: () =>
                                      setState(() => _fotoFiles.removeAt(i)),
                                );
                              }),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _sectionHeader(
                            icon: Icons.description_outlined,
                            title: 'Criticità, spostamenti e note',
                          ),
                          TextFormField(
                            controller: _motiviCtrl,
                            maxLines: 2,
                            decoration: const InputDecoration(
                              labelText:
                                  'Motivi della non sufficiente percorribilità',
                            ),
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _daEffettuareCtrl,
                            maxLines: 2,
                            decoration: const InputDecoration(
                              labelText: 'Interventi da effettuare',
                            ),
                          ),
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _kmCtrl,
                            keyboardType:
                                const TextInputType.numberWithOptions(
                              decimal: true,
                            ),
                            decoration: const InputDecoration(
                              labelText: 'Km auto effettuati',
                              prefixIcon: Icon(Icons.directions_car_outlined),
                            ),
                          ),
                          const SizedBox(height: 12),
                          OutlinedButton.icon(
                            onPressed: _pickSpeseFromGallery,
                            icon: const Icon(Icons.receipt_long),
                            label: const Text(
                              'Allega scontrini / fatture da galleria',
                            ),
                          ),
                          if (_speseFiles.isNotEmpty) ...[
                            const SizedBox(height: 10),
                            Wrap(
                              spacing: 8,
                              runSpacing: 8,
                              children: List.generate(_speseFiles.length, (i) {
                                return Chip(
                                  avatar: const Icon(
                                    Icons.receipt_outlined,
                                    size: 16,
                                    color: CaiTheme.bluScuro,
                                  ),
                                  label: Text(_speseFiles[i].filename),
                                  onDeleted: () =>
                                      setState(() => _speseFiles.removeAt(i)),
                                );
                              }),
                            ),
                          ],
                          const SizedBox(height: 12),
                          TextFormField(
                            controller: _noteCtrl,
                            maxLines: 3,
                            decoration: const InputDecoration(
                              labelText: 'Note ed osservazioni',
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  SizedBox(
                    height: 50,
                    child: ElevatedButton.icon(
                      onPressed: _isSending ? null : _submit,
                      icon: _isSending
                          ? const SizedBox(
                              width: 18,
                              height: 18,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                color: CaiTheme.baseWhite,
                              ),
                            )
                          : const Icon(Icons.send),
                      label: Text(
                        _isSending ? 'Invio in corso...' : 'Invia report',
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}