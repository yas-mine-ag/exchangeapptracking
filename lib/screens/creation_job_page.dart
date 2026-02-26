import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../main.dart'; // AppColors

class CreationJobPage extends StatefulWidget {
  const CreationJobPage({super.key});

  @override
  State<CreationJobPage> createState() => _CreationJobPageState();
}

// ── Each container block holds its own 4 fields ──────────────────────────────
class _ContainerBlock {
  String? type;
  final numberCtrl = TextEditingController();
  String? wilaya;
  String? commune;

  void dispose() => numberCtrl.dispose();
}

class _CreationJobPageState extends State<CreationJobPage> {
  int _step = 1;

  // Step 1 — list of full container blocks
  final List<_ContainerBlock> _blocks = [_ContainerBlock()];

  // Step 2 fields
  String? _importerName;
  final _dateCtrl = TextEditingController();
  String? _port;
  String? _terminal;

  bool _submitted = false;

  final _containerTypes = ['20 Dry', '40 Dry', '40 HC', '20 Reefer', '40 Reefer', 'Open Top'];
  final _wilayas        = ['Alger', 'Oran', 'Constantine', 'Annaba', 'Béjaïa', 'Blida', 'Tizi Ouzou'];
  final _communes       = ['Kouba', 'Dar El Beida', 'Bab Ezzouar', 'Hussein Dey', 'El Harrach'];
  final _ports          = ["Port d'Alger", "Port d'Oran", "Port d'Annaba", "Port de Béjaïa"];
  final _terminals      = ['DPW', 'Terminal 5', 'Terminal 6', 'BMT'];
  final List<String> _importers = [
    'Touati Mohamed',
    'Saidi Ahmed',
    'Messaoudi Mourad',
    'Yahiaoui Salim',
  ];

  @override
  void dispose() {
    for (final b in _blocks) b.dispose();
    _dateCtrl.dispose();
    super.dispose();
  }

  // ── Build ──────────────────────────────────────────────────────────────
  @override
  Widget build(BuildContext context) {
    if (_submitted) return _buildSuccessScreen(context);
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          Image.asset('assets/port.jpg', fit: BoxFit.cover),
          Container(color: Colors.black.withOpacity(0.45)),
          SafeArea(
            child: Column(
              children: [
                _buildAppBar(),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(20, 12, 20, 0),
                    child: SingleChildScrollView(
                      child: Container(
                        width: double.infinity,
                        decoration: BoxDecoration(
                          color: Colors.white.withOpacity(0.92),
                          borderRadius: BorderRadius.circular(16),
                        ),
                        padding: const EdgeInsets.all(20),
                        child: _step == 1 ? _buildStep1() : _buildStep2(),
                      ),
                    ),
                  ),
                ),
                _buildBottomButton(),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ── AppBar ─────────────────────────────────────────────────────────────
  Widget _buildAppBar() {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: Row(
        children: [
          IconButton(
            icon: const Icon(Icons.arrow_back, color: AppColors.white),
            onPressed: () {
              if (_step == 2) {
                setState(() => _step = 1);
              } else {
                Navigator.pop(context);
              }
            },
          ),
          const Expanded(
            child: Text(
              'Create Job',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: AppColors.white,
                fontSize: 20,
                fontWeight: FontWeight.w800,
              ),
            ),
          ),
          const SizedBox(width: 48),
        ],
      ),
    );
  }

  // ── Bottom button ──────────────────────────────────────────────────────
  Widget _buildBottomButton() {
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
      child: SizedBox(
        width: double.infinity,
        height: 52,
        child: ElevatedButton(
          onPressed: () {
            if (_step == 1) {
              setState(() => _step = 2);
            } else {
              setState(() => _submitted = true);
            }
          },
          style: ElevatedButton.styleFrom(
            backgroundColor: AppColors.orange,
            shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12)),
          ),
          child: _step == 1
              ? const Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Next',
                  style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      color: AppColors.white)),
              SizedBox(width: 8),
              Icon(Icons.arrow_forward,
                  color: AppColors.white, size: 18),
            ],
          )
              : const Text(
            'Create',
            style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w700,
                color: AppColors.white),
          ),
        ),
      ),
    );
  }

  // ══ STEP 1 ════════════════════════════════════════════════════════════
  Widget _buildStep1() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [

        // ── One full block per container ────────────────────────────────
        ...List.generate(_blocks.length, (i) => _buildContainerBlock(i)),

        const SizedBox(height: 8),

        // ── "+" Add another full container block ────────────────────────
        Center(
          child: GestureDetector(
            onTap: () => setState(() => _blocks.add(_ContainerBlock())),
            child: Container(
              width: 44,
              height: 44,
              decoration: BoxDecoration(
                color: AppColors.orange,
                shape: BoxShape.circle,
                boxShadow: [
                  BoxShadow(
                    color: AppColors.orange.withOpacity(0.4),
                    blurRadius: 10,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: const Icon(Icons.add, color: Colors.white, size: 26),
            ),
          ),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  // ── Single container block: type + number + wilaya + commune ───────────
  Widget _buildContainerBlock(int i) {
    final block = _blocks[i];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [

        // ── Block header ───────────────────────────────────────────────
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(
              _blocks.length > 1 ? 'Container #${i + 1}' : 'Container',
              style: const TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w800,
                color: AppColors.navy,
              ),
            ),
            if (_blocks.length > 1)
              GestureDetector(
                onTap: () => setState(() {
                  _blocks[i].dispose();
                  _blocks.removeAt(i);
                }),
                child: Container(
                  padding: const EdgeInsets.all(4),
                  decoration: BoxDecoration(
                    color: Colors.red.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(6),
                  ),
                  child: const Icon(Icons.delete_outline,
                      color: Colors.redAccent, size: 18),
                ),
              ),
          ],
        ),
        const SizedBox(height: 10),

        // ── Container type ─────────────────────────────────────────────
        _fieldLabel('Containers type *'),
        const SizedBox(height: 6),
        _dropdown(
          hint: 'Select type',
          value: block.type,
          items: _containerTypes,
          onChanged: (v) => setState(() => block.type = v),
        ),
        const SizedBox(height: 12),

        // ── Container number ───────────────────────────────────────────
        _fieldLabel('Containers Number *'),
        const SizedBox(height: 6),
        TextFormField(
          controller: block.numberCtrl,
          keyboardType: TextInputType.number,
          inputFormatters: [FilteringTextInputFormatter.digitsOnly],
          decoration: const InputDecoration(hintText: '0'),
        ),
        const SizedBox(height: 12),

        // ── Wilaya ─────────────────────────────────────────────────────
        _fieldLabel('Wilaya *'),
        const SizedBox(height: 6),
        _dropdown(
          hint: 'Select wilaya',
          value: block.wilaya,
          items: _wilayas,
          onChanged: (v) => setState(() => block.wilaya = v),
        ),
        const SizedBox(height: 12),

        // ── Commune ────────────────────────────────────────────────────
        _fieldLabel('Communes *'),
        const SizedBox(height: 6),
        _dropdown(
          hint: 'Select commune',
          value: block.commune,
          items: _communes,
          onChanged: (v) => setState(() => block.commune = v),
        ),

        // ── Divider between blocks ─────────────────────────────────────
        if (i < _blocks.length - 1)
          const Padding(
            padding: EdgeInsets.symmetric(vertical: 18),
            child: Divider(color: AppColors.inputBorder, thickness: 1.5),
          )
        else
          const SizedBox(height: 16),
      ],
    );
  }

  // ══ STEP 2 ════════════════════════════════════════════════════════════
  Widget _buildStep2() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        _fieldLabel('Importer name *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Select importer',
          value: _importerName,
          items: _importers,
          onChanged: (v) => setState(() => _importerName = v),
        ),

        TextButton.icon(
          onPressed: () => _showAddImporterDialog(context),
          icon: const Icon(Icons.add, color: AppColors.orange, size: 16),
          label: const Text(
            'Add new importer',
            style: TextStyle(color: AppColors.orange, fontSize: 13),
          ),
          style: TextButton.styleFrom(padding: EdgeInsets.zero),
        ),

        const SizedBox(height: 16),

        _fieldLabel('Date *'),
        const SizedBox(height: 8),
        TextFormField(
          controller: _dateCtrl,
          readOnly: true,
          decoration: const InputDecoration(
            hintText: 'Select date',
            suffixIcon: Icon(Icons.calendar_today_outlined,
                color: AppColors.orange),
          ),
          onTap: () async {
            final picked = await showDatePicker(
              context: context,
              initialDate: DateTime.now(),
              firstDate: DateTime.now(),
              lastDate: DateTime.now().add(const Duration(days: 365)),
              builder: (ctx, child) => Theme(
                data: ThemeData.light().copyWith(
                  colorScheme: const ColorScheme.light(
                      primary: AppColors.orange),
                ),
                child: child!,
              ),
            );
            if (picked != null) {
              setState(() {
                _dateCtrl.text =
                '${picked.day.toString().padLeft(2, '0')}/${picked.month.toString().padLeft(2, '0')}/${picked.year}';
              });
            }
          },
        ),
        const SizedBox(height: 16),

        _fieldLabel('Port of *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Select port',
          value: _port,
          items: _ports,
          onChanged: (v) => setState(() => _port = v),
        ),
        const SizedBox(height: 16),

        _fieldLabel('Terminal *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Select terminal',
          value: _terminal,
          items: _terminals,
          onChanged: (v) => setState(() => _terminal = v),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  // ── Add importer dialog ────────────────────────────────────────────────
  void _showAddImporterDialog(BuildContext context) {
    final nameCtrl  = TextEditingController();
    final phoneCtrl = TextEditingController();
    final emailCtrl = TextEditingController();

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16)),
        title: const Text('Add new importer',
            style: TextStyle(
                fontWeight: FontWeight.w800, color: AppColors.navy)),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
                controller: nameCtrl,
                decoration:
                const InputDecoration(hintText: 'Full name')),
            const SizedBox(height: 12),
            TextFormField(
                controller: phoneCtrl,
                keyboardType: TextInputType.phone,
                decoration:
                const InputDecoration(hintText: 'Phone number')),
            const SizedBox(height: 12),
            TextFormField(
                controller: emailCtrl,
                keyboardType: TextInputType.emailAddress,
                decoration:
                const InputDecoration(hintText: 'Email address')),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Cancel',
                style: TextStyle(color: AppColors.greyText)),
          ),
          ElevatedButton(
            onPressed: () {
              if (nameCtrl.text.trim().isNotEmpty) {
                setState(() {
                  _importers.add(nameCtrl.text.trim());
                  _importerName = nameCtrl.text.trim();
                });
              }
              Navigator.pop(ctx);
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.orange,
              minimumSize: const Size(80, 40),
            ),
            child: const Text('Add',
                style: TextStyle(color: AppColors.white)),
          ),
        ],
      ),
    );
  }

  // ══ SUCCESS ════════════════════════════════════════════════════════════
  Widget _buildSuccessScreen(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.grey,
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 100,
                height: 100,
                decoration: BoxDecoration(
                  color: AppColors.success.withOpacity(0.12),
                  shape: BoxShape.circle,
                ),
                child: const Icon(Icons.check_circle,
                    color: AppColors.success, size: 60),
              ),
              const SizedBox(height: 24),
              const Text('Job Created!',
                  style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.w800,
                      color: AppColors.navy),
                  textAlign: TextAlign.center),
              const SizedBox(height: 12),
              const Text(
                'Your job has been created successfully.\nA driver will be assigned shortly.',
                textAlign: TextAlign.center,
                style: TextStyle(
                    color: AppColors.greyText,
                    fontSize: 15,
                    height: 1.5),
              ),
              const SizedBox(height: 40),
              ElevatedButton(
                onPressed: () =>
                    Navigator.pushReplacementNamed(context, '/home'),
                child: const Text('Back to Home',
                    style: TextStyle(
                        fontSize: 16, fontWeight: FontWeight.w700)),
              ),
              const SizedBox(height: 14),
              TextButton(
                onPressed: () => setState(() {
                  _submitted = false;
                  _step = 1;
                  for (final b in _blocks) b.dispose();
                  _blocks
                    ..clear()
                    ..add(_ContainerBlock());
                  _importerName = null;
                  _dateCtrl.clear();
                  _port = null;
                  _terminal = null;
                }),
                child: const Text('Create another job',
                    style: TextStyle(color: AppColors.navy)),
              ),
            ],
          ),
        ),
      ),
    );
  }

  // ── Helpers ────────────────────────────────────────────────────────────
  Widget _dropdown({
    required String hint,
    required String? value,
    required List<String> items,
    required ValueChanged<String?> onChanged,
  }) {
    return DropdownButtonFormField<String>(
      value: value,
      hint: Text(hint,
          style: const TextStyle(
              color: AppColors.greyText, fontSize: 14)),
      decoration: InputDecoration(
        filled: true,
        fillColor: AppColors.white,
        border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide:
            const BorderSide(color: AppColors.inputBorder)),
        enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide:
            const BorderSide(color: AppColors.inputBorder)),
        focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(
                color: AppColors.orange, width: 1.5)),
      ),
      items: items
          .map((item) =>
          DropdownMenuItem(value: item, child: Text(item)))
          .toList(),
      onChanged: onChanged,
    );
  }

  Widget _fieldLabel(String text) => Text(
    text,
    style: const TextStyle(
        fontSize: 13,
        fontWeight: FontWeight.w600,
        color: AppColors.darkText),
  );
}