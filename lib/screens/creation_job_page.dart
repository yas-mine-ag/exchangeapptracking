import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../main.dart'; // AppColors

class CreationJobPage extends StatefulWidget {
  const CreationJobPage({super.key});

  @override
  State<CreationJobPage> createState() => _CreationJobPageState();
}

class _CreationJobPageState extends State<CreationJobPage> {
  int _step = 1;

  // Step 1 fields
  String? _containerType;
  final _containerNumberCtrl = TextEditingController();
  String? _wilaya;
  String? _commune;

  // Step 2 fields
  String? _importerName;
  final _dateCtrl = TextEditingController();
  String? _port;
  String? _terminal;

  bool _submitted = false;

  final _containerTypes = ['20 Dry', '40 Dry', '40 HC', '20 Reefer', '40 Reefer', 'Open Top'];
  final _wilayas = ['Alger', 'Oran', 'Constantine', 'Annaba', 'Béjaïa', 'Blida', 'Tizi Ouzou'];
  final _communes = ['Kouba', 'Dar El Beida', 'Bab Ezzouar', 'Hussein Dey', 'El Harrach'];
  final _ports = ["Port d'Alger", "Port d'Oran", "Port d'Annaba", "Port de Béjaïa"];
  final _terminals = ['DPW', 'Terminal 5', 'Terminal 6', 'BMT'];
  final List<String> _importers = [
    'Touati Mohamed',
    'Saidi Ahmed',
    'Messaoudi Mourad',
    'Yahiaoui Salim',
  ];

  @override
  void dispose() {
    _containerNumberCtrl.dispose();
    _dateCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_submitted) return _buildSuccessScreen(context);
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ── Port background image ──
          Image.asset('assets/port.jpg', fit: BoxFit.cover),

          // ── Dark overlay ──
          Container(color: Colors.black.withOpacity(0.45)),

          // ── Content ──
          SafeArea(
            child: Column(
              children: [
                // ── AppBar ──
                Padding(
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
                ),

                // ── Floating white card (not full height) ──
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

                // ── Button OUTSIDE the card at the bottom ──
                Padding(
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
                          borderRadius: BorderRadius.circular(12),
                        ),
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
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ══ STEP 1 ══
  Widget _buildStep1() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        _fieldLabel('Containers type *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Select type',
          value: _containerType,
          items: _containerTypes,
          onChanged: (v) => setState(() => _containerType = v),
        ),
        const SizedBox(height: 16),

        _fieldLabel('Containers Number *'),
        const SizedBox(height: 8),
        TextFormField(
          controller: _containerNumberCtrl,
          keyboardType: TextInputType.number,
          inputFormatters: [FilteringTextInputFormatter.digitsOnly],
          decoration: const InputDecoration(hintText: '0'),
        ),
        const SizedBox(height: 16),

        _fieldLabel('Wilaya *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Algiers',
          value: _wilaya,
          items: _wilayas,
          onChanged: (v) => setState(() => _wilaya = v),
        ),
        const SizedBox(height: 16),

        _fieldLabel('Communes *'),
        const SizedBox(height: 8),
        _dropdown(
          hint: 'Kouba',
          value: _commune,
          items: _communes,
          onChanged: (v) => setState(() => _commune = v),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  // ══ STEP 2 ══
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

        // Add new importer link
        TextButton.icon(
          onPressed: () => _showAddImporterDialog(context),
          icon: const Icon(Icons.add, color: AppColors.orange, size: 16),
          label: const Text(
            'Add new importer',
            style: TextStyle(color: AppColors.orange, fontSize: 13),
          ),
          style: TextButton.styleFrom(padding: EdgeInsets.zero),
        ),

        // Show importers list below like in screenshot
        ...(_importers.map((name) => Padding(
          padding: const EdgeInsets.symmetric(vertical: 3),
          child: Text(
            name,
            style: const TextStyle(
              fontSize: 13,
              color: AppColors.darkText,
            ),
          ),
        ))),

        const SizedBox(height: 16),

        _fieldLabel('Date *'),
        const SizedBox(height: 8),
        TextFormField(
          controller: _dateCtrl,
          readOnly: true,
          decoration: const InputDecoration(
            hintText: 'Select date',
            suffixIcon: Icon(Icons.calendar_today_outlined, color: AppColors.orange),
          ),
          onTap: () async {
            final picked = await showDatePicker(
              context: context,
              initialDate: DateTime.now(),
              firstDate: DateTime.now(),
              lastDate: DateTime.now().add(const Duration(days: 365)),
              builder: (ctx, child) => Theme(
                data: ThemeData.light().copyWith(
                  colorScheme: const ColorScheme.light(primary: AppColors.orange),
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

  void _showAddImporterDialog(BuildContext context) {
    final nameCtrl = TextEditingController();
    final phoneCtrl = TextEditingController();
    final emailCtrl = TextEditingController();

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        title: const Text('Add new importer',
            style: TextStyle(fontWeight: FontWeight.w800, color: AppColors.navy)),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
                controller: nameCtrl,
                decoration: const InputDecoration(hintText: 'Full name')),
            const SizedBox(height: 12),
            TextFormField(
                controller: phoneCtrl,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(hintText: 'Phone number')),
            const SizedBox(height: 12),
            TextFormField(
                controller: emailCtrl,
                keyboardType: TextInputType.emailAddress,
                decoration: const InputDecoration(hintText: 'Email address')),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Cancel', style: TextStyle(color: AppColors.greyText)),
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
            child: const Text('Add', style: TextStyle(color: AppColors.white)),
          ),
        ],
      ),
    );
  }

  // ══ SUCCESS ══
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
                child: const Icon(Icons.check_circle, color: AppColors.success, size: 60),
              ),
              const SizedBox(height: 24),
              const Text('Job Created!',
                  style: TextStyle(
                      fontSize: 24, fontWeight: FontWeight.w800, color: AppColors.navy),
                  textAlign: TextAlign.center),
              const SizedBox(height: 12),
              const Text(
                'Your job has been created successfully.\nA driver will be assigned shortly.',
                textAlign: TextAlign.center,
                style: TextStyle(color: AppColors.greyText, fontSize: 15, height: 1.5),
              ),
              const SizedBox(height: 40),
              ElevatedButton(
                onPressed: () => Navigator.pushReplacementNamed(context, '/home'),
                child: const Text('Back to Home',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
              ),
              const SizedBox(height: 14),
              TextButton(
                onPressed: () => setState(() {
                  _submitted = false;
                  _step = 1;
                  _containerType = null;
                  _containerNumberCtrl.clear();
                  _wilaya = null;
                  _commune = null;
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

  Widget _dropdown({
    required String hint,
    required String? value,
    required List<String> items,
    required ValueChanged<String?> onChanged,
  }) {
    return DropdownButtonFormField<String>(
      value: value,
      hint: Text(hint, style: const TextStyle(color: AppColors.greyText, fontSize: 14)),
      decoration: InputDecoration(
        filled: true,
        fillColor: AppColors.white,
        border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.inputBorder)),
        enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.inputBorder)),
        focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.orange, width: 1.5)),
      ),
      items: items
          .map((item) => DropdownMenuItem(value: item, child: Text(item)))
          .toList(),
      onChanged: onChanged,
    );
  }

  Widget _fieldLabel(String text) => Text(
    text,
    style: const TextStyle(
        fontSize: 13, fontWeight: FontWeight.w600, color: AppColors.darkText),
  );
}