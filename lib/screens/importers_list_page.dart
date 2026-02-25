import 'package:flutter/material.dart';
import '../main.dart'; // AppColors
import 'add_importers_page.dart';

class Importer {
  final String name;
  final String phone;
  final String email;

  Importer({required this.name, required this.phone, required this.email});
}

class ImportersListPage extends StatefulWidget {
  const ImportersListPage({super.key});

  @override
  State<ImportersListPage> createState() => _ImportersListPageState();
}

class _ImportersListPageState extends State<ImportersListPage> {
  final List<Importer> _importers = [
    Importer(name: 'Touati Mohamed',   phone: '0550694097', email: 'Touatimohamed1975@gmail.com'),
    Importer(name: 'Saidi Ahmed',      phone: '0658941520', email: 'Saidiahmed16@gmail.com'),
    Importer(name: 'Messaoudi Mourad', phone: '0644640015', email: 'MessaoudiM1070@gmail.com'),
    Importer(name: 'Yahiaoui Salim',   phone: '0774541057', email: 'Yahiaousalim021980@gmail.com'),
    Importer(name: 'Sahraoui Redha',   phone: '0660765448', email: ''),
  ];

  String _search = '';

  List<Importer> get _filtered => _importers
      .where((i) => i.name.toLowerCase().contains(_search.toLowerCase()))
      .toList();

  void _deleteImporter(int index) {
    final realIndex = _importers.indexOf(_filtered[index]);
    setState(() => _importers.removeAt(realIndex));
  }

  void _addImporter() async {
    final result = await Navigator.push<Importer>(
      context,
      MaterialPageRoute(builder: (_) => const AddImporterPage()),
    );
    if (result != null) {
      setState(() => _importers.add(result));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.grey,
      appBar: AppBar(
        backgroundColor: AppColors.navy,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back, color: AppColors.white),
          onPressed: () => Navigator.pop(context),
        ),
        title: const Text(
          'Importers list',
          style: TextStyle(color: AppColors.white, fontWeight: FontWeight.w800, fontSize: 20),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.settings_outlined, color: AppColors.white),
            onPressed: () {},
          ),
        ],
      ),
      body: Column(
        children: [
          // ── Add to list button (solid orange) ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: GestureDetector(
              onTap: _addImporter,
              child: Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(vertical: 14),
                decoration: BoxDecoration(
                  color: AppColors.orange,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.add, color: AppColors.white, size: 20),
                    SizedBox(width: 8),
                    Text(
                      'Add to list',
                      style: TextStyle(
                        color: AppColors.white,
                        fontWeight: FontWeight.w700,
                        fontSize: 15,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),

          // ── Search bar ──
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
            child: TextField(
              onChanged: (v) => setState(() => _search = v),
              decoration: InputDecoration(
                hintText: 'Search',
                prefixIcon: const Icon(Icons.search, color: AppColors.greyText),
                filled: true,
                fillColor: AppColors.white,
                contentPadding: const EdgeInsets.symmetric(vertical: 12),
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: const BorderSide(color: AppColors.inputBorder),
                ),
                enabledBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: const BorderSide(color: AppColors.inputBorder),
                ),
                focusedBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: const BorderSide(color: AppColors.orange, width: 1.5),
                ),
              ),
            ),
          ),

          // ── Importers list ──
          Expanded(
            child: ListView.separated(
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
              itemCount: _filtered.length,
              separatorBuilder: (_, __) => const SizedBox(height: 10),
              itemBuilder: (context, index) {
                final imp = _filtered[index];
                return Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppColors.white,
                    borderRadius: BorderRadius.circular(14),
                    boxShadow: [
                      BoxShadow(
                        color: Colors.black.withOpacity(0.05),
                        blurRadius: 8,
                        offset: const Offset(0, 2),
                      ),
                    ],
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // ── Top row: person icon + name + modifier + delete ──
                      Row(
                        children: [
                          const Icon(Icons.person_outline, color: AppColors.navy, size: 20),
                          const SizedBox(width: 6),
                          Expanded(
                            child: Text(
                              imp.name,
                              style: const TextStyle(
                                fontWeight: FontWeight.w700,
                                fontSize: 14,
                                color: AppColors.navy,
                              ),
                            ),
                          ),
                          // Modifier button
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                            decoration: BoxDecoration(
                              color: AppColors.orange,
                              borderRadius: BorderRadius.circular(6),
                            ),
                            child: const Row(
                              children: [
                                Icon(Icons.edit, color: AppColors.white, size: 12),
                                SizedBox(width: 4),
                                Text(
                                  'Modifier',
                                  style: TextStyle(color: AppColors.white, fontSize: 11, fontWeight: FontWeight.w600),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 6),
                          // Delete button (red)
                          GestureDetector(
                            onTap: () => _deleteImporter(index),
                            child: Container(
                              padding: const EdgeInsets.all(5),
                              decoration: BoxDecoration(
                                color: Colors.red,
                                borderRadius: BorderRadius.circular(6),
                              ),
                              child: const Icon(Icons.delete_outline, color: AppColors.white, size: 16),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 6),
                      // ── Phone ──
                      Row(
                        children: [
                          const Icon(Icons.phone, size: 14, color: AppColors.greyText),
                          const SizedBox(width: 6),
                          Text(
                            imp.phone,
                            style: const TextStyle(fontSize: 13, color: AppColors.navy, fontWeight: FontWeight.w600),
                          ),
                        ],
                      ),
                      // ── Email ──
                      if (imp.email.isNotEmpty) ...[
                        const SizedBox(height: 4),
                        Row(
                          children: [
                            const Icon(Icons.email_outlined, size: 14, color: AppColors.greyText),
                            const SizedBox(width: 6),
                            Expanded(
                              child: Text(
                                imp.email,
                                style: const TextStyle(fontSize: 12, color: AppColors.greyText),
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          ],
                        ),
                      ],
                    ],
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}