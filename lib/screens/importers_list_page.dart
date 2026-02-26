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
    // ✅ If user filled the form and came back, add to list immediately
    if (result != null) {
      setState(() => _importers.add(result));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ── Background port image ──────────────────────────────────────
          Image.asset('assets/port.jpg', fit: BoxFit.cover),

          // ── Dark overlay ───────────────────────────────────────────────
          Container(color: Colors.black.withOpacity(0.45)),

          // ── Content ────────────────────────────────────────────────────
          SafeArea(
            child: Column(
              children: [
                // ── AppBar ────────────────────────────────────────────────
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 4),
                  child: Row(
                    children: [
                      IconButton(
                        icon: const Icon(Icons.arrow_back, color: AppColors.white),
                        onPressed: () => Navigator.pop(context),
                      ),
                      const Expanded(
                        child: Text(
                          'Importers list',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            color: AppColors.white,
                            fontWeight: FontWeight.w800,
                            fontSize: 20,
                          ),
                        ),
                      ),
                      IconButton(
                        icon: const Icon(Icons.settings_outlined, color: AppColors.white),
                        onPressed: () {},
                      ),
                    ],
                  ),
                ),

                // ── "Add to list" button ──────────────────────────────────
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
                  child: GestureDetector(
                    onTap: _addImporter,
                    child: Container(
                      width: double.infinity,
                      padding: const EdgeInsets.symmetric(vertical: 14),
                      decoration: BoxDecoration(
                        color: Colors.white.withOpacity(0.15),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                            color: Colors.white.withOpacity(0.4), width: 1.5),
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

                // ── Search bar ────────────────────────────────────────────
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
                  child: TextField(
                    onChanged: (v) => setState(() => _search = v),
                    style: const TextStyle(color: AppColors.darkText),
                    decoration: InputDecoration(
                      hintText: 'Search',
                      prefixIcon:
                      const Icon(Icons.search, color: AppColors.greyText),
                      filled: true,
                      fillColor: Colors.white.withOpacity(0.92),
                      contentPadding:
                      const EdgeInsets.symmetric(vertical: 12),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                        borderSide:
                        const BorderSide(color: AppColors.inputBorder),
                      ),
                      enabledBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                        borderSide:
                        const BorderSide(color: AppColors.inputBorder),
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                        borderSide: const BorderSide(
                            color: AppColors.orange, width: 1.5),
                      ),
                    ),
                  ),
                ),

                // ── Importers list ────────────────────────────────────────
                Expanded(
                  child: _filtered.isEmpty
                      ? Center(
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(Icons.people_outline,
                            size: 56,
                            color: Colors.white.withOpacity(0.5)),
                        const SizedBox(height: 12),
                        Text(
                          'No importers found',
                          style: TextStyle(
                              color: Colors.white.withOpacity(0.7),
                              fontSize: 15),
                        ),
                      ],
                    ),
                  )
                      : ListView.separated(
                    padding:
                    const EdgeInsets.fromLTRB(16, 4, 16, 24),
                    itemCount: _filtered.length,
                    separatorBuilder: (_, __) =>
                    const SizedBox(height: 10),
                    itemBuilder: (context, index) {
                      final imp = _filtered[index];
                      return Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white.withOpacity(0.92),
                          borderRadius: BorderRadius.circular(14),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withOpacity(0.08),
                              blurRadius: 8,
                              offset: const Offset(0, 2),
                            ),
                          ],
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            // ── Name row ────────────────────────
                            Row(
                              children: [
                                const Icon(Icons.person_outline,
                                    color: AppColors.navy, size: 20),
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
                                // Edit button
                                Container(
                                  padding: const EdgeInsets.symmetric(
                                      horizontal: 10, vertical: 4),
                                  decoration: BoxDecoration(
                                    color: AppColors.orange,
                                    borderRadius:
                                    BorderRadius.circular(6),
                                  ),
                                  child: const Row(
                                    children: [
                                      Icon(Icons.edit,
                                          color: AppColors.white,
                                          size: 12),
                                      SizedBox(width: 4),
                                      Text(
                                        'Modifier',
                                        style: TextStyle(
                                            color: AppColors.white,
                                            fontSize: 11,
                                            fontWeight:
                                            FontWeight.w600),
                                      ),
                                    ],
                                  ),
                                ),
                                const SizedBox(width: 6),
                                // Delete button
                                GestureDetector(
                                  onTap: () =>
                                      _deleteImporter(index),
                                  child: Container(
                                    padding: const EdgeInsets.all(5),
                                    decoration: BoxDecoration(
                                      color: Colors.red,
                                      borderRadius:
                                      BorderRadius.circular(6),
                                    ),
                                    child: const Icon(
                                        Icons.delete_outline,
                                        color: AppColors.white,
                                        size: 16),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 6),
                            // ── Phone ────────────────────────────
                            Row(
                              children: [
                                const Icon(Icons.phone,
                                    size: 14,
                                    color: AppColors.greyText),
                                const SizedBox(width: 6),
                                Text(
                                  'Phone num : ${imp.phone}',
                                  style: const TextStyle(
                                      fontSize: 13,
                                      color: AppColors.navy,
                                      fontWeight: FontWeight.w600),
                                ),
                              ],
                            ),
                            // ── Email ─────────────────────────────
                            if (imp.email.isNotEmpty) ...[
                              const SizedBox(height: 4),
                              Row(
                                children: [
                                  const Icon(Icons.email_outlined,
                                      size: 14,
                                      color: AppColors.greyText),
                                  const SizedBox(width: 6),
                                  Expanded(
                                    child: Text(
                                      'E-mail : ${imp.email}',
                                      style: const TextStyle(
                                          fontSize: 12,
                                          color: AppColors.greyText),
                                      overflow:
                                      TextOverflow.ellipsis,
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
          ),
        ],
      ),
    );
  }
}