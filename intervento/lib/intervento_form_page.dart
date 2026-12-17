import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';

const String kAppsScriptUrl =
    'https://script.google.com/macros/s/AKfycbxa5aWPG76qy2uUMiQrASLhpxWHKZyje_QdiPchq7iXNDveEmwToXHAO59bg9RHXTKbYA/exec';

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

  /// Flusso 1: scatto immediato con fotocamera sul campo.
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

  /// Flusso 2: selezione multipla dalla galleria per inserimento a posteriori.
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

  /// Selezione multipla foto scontrini/ricevute dalla galleria.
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
          backgroundColor: Colors.red.shade700,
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Report Intervento Sentieri')),
      body: Form(
        key: _formKey,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            TextFormField(
              controller: _cfCtrl,
              textCapitalization: TextCapitalization.characters,
              decoration: const InputDecoration(
                labelText: 'Codice Fiscale operatore *',
                border: OutlineInputBorder(),
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Campo obbligatorio' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _sentieroCtrl,
              decoration: const InputDecoration(
                labelText: 'Numero del sentiero *',
                hintText: 'es. 100C',
                border: OutlineInputBorder(),
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Campo obbligatorio' : null,
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _trattoCtrl,
              decoration: const InputDecoration(
                labelText: 'Tratto oggetto di manutenzione *',
                border: OutlineInputBorder(),
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Campo obbligatorio' : null,
            ),
            const SizedBox(height: 16),
            const Text(
              'Tipo intervento *',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            Row(
              children: ['Ordinario', 'Straordinario'].map((tipo) {
                return Expanded(
                  child: RadioListTile<String>(
                    title: Text(tipo),
                    value: tipo,
                    groupValue: _tipoIntervento,
                    onChanged: (v) => setState(() => _tipoIntervento = v!),
                    contentPadding: EdgeInsets.zero,
                  ),
                );
              }).toList(),
            ),
            if (_tipoIntervento == 'Straordinario') ...[
              TextFormField(
                controller: _descStraordCtrl,
                maxLines: 3,
                decoration: const InputDecoration(
                  labelText: 'Descrizione intervento straordinario *',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 12),
            ],
            ListTile(
              contentPadding: EdgeInsets.zero,
              title: Text(
                'Data intervento: ${_dataIntervento.day.toString().padLeft(2, '0')}/${_dataIntervento.month.toString().padLeft(2, '0')}/${_dataIntervento.year}',
              ),
              trailing: const Icon(Icons.calendar_today),
              onTap: () async {
                final picked = await showDatePicker(
                  context: context,
                  initialDate: _dataIntervento,
                  firstDate: DateTime(2020),
                  lastDate: DateTime(2100),
                );
                if (picked != null) setState(() => _dataIntervento = picked);
              },
            ),
            const Divider(),
            const Text(
              'Intervento effettuato *',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            ..._opzioniLavori.map((lavoro) {
              return CheckboxListTile(
                contentPadding: EdgeInsets.zero,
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
              TextFormField(
                controller: _altroLavoroCtrl,
                decoration: const InputDecoration(
                  labelText: 'Specifica altro intervento',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 12),
            ],
            DropdownButtonFormField<String>(
              value: _statoAttuale,
              decoration: const InputDecoration(
                labelText: 'Stato attuale del tratto *',
                border: OutlineInputBorder(),
              ),
              items: _opzioniStato
                  .map((s) => DropdownMenuItem(value: s, child: Text(s)))
                  .toList(),
              onChanged: (v) => setState(() => _statoAttuale = v!),
            ),
            const SizedBox(height: 16),
            const Text(
              'Foto intervento (sul momento o da galleria a posteriori)',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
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
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: List.generate(_fotoFiles.length, (i) {
                  return Chip(
                    label: Text(_fotoFiles[i].filename),
                    onDeleted: () => setState(() => _fotoFiles.removeAt(i)),
                  );
                }),
              ),
            ],
            const SizedBox(height: 16),
            TextFormField(
              controller: _motiviCtrl,
              maxLines: 2,
              decoration: const InputDecoration(
                labelText: 'Motivi della non sufficiente percorribilità',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _daEffettuareCtrl,
              maxLines: 2,
              decoration: const InputDecoration(
                labelText: 'Interventi da effettuare',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 12),
            TextFormField(
              controller: _kmCtrl,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(
                labelText: 'Km auto effettuati',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 12),
            OutlinedButton.icon(
              onPressed: _pickSpeseFromGallery,
              icon: const Icon(Icons.receipt_long),
              label: const Text('Allega scontrini / fatture da galleria'),
            ),
            if (_speseFiles.isNotEmpty) ...[
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: List.generate(_speseFiles.length, (i) {
                  return Chip(
                    label: Text(_speseFiles[i].filename),
                    onDeleted: () => setState(() => _speseFiles.removeAt(i)),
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
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              height: 48,
              child: ElevatedButton.icon(
                onPressed: _isSending ? null : _submit,
                icon: _isSending
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Icon(Icons.send),
                label: Text(_isSending ? 'Invio in corso...' : 'Invia report'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}