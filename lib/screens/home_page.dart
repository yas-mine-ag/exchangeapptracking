import 'package:flutter/material.dart';
import '../main.dart'; // AppColors
import 'profil_transitaire_page.dart';
import '../models/user.dart';

class HomePage extends StatefulWidget {
  final User user;

  const HomePage({super.key, required this.user});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int _currentTab = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _currentTab == 0
          ? _AccueilTab(user: widget.user)
          : _currentTab == 4
          ? const ProfilTransitairePage(isEmbedded: true)
          : _PlaceholderTab(index: _currentTab),
      bottomNavigationBar: _BottomNav(
        currentIndex: _currentTab,
        onTap: (index) => setState(() => _currentTab = index),
      ),
    );
  }
}

// ── Placeholder ──────────────────────────────────────────────────────────────
class _PlaceholderTab extends StatelessWidget {
  final int index;
  const _PlaceholderTab({required this.index});
  @override
  Widget build(BuildContext context) {
    return const Center(
        child: CircularProgressIndicator(color: AppColors.orange));
  }
}

// ── Bottom Nav ───────────────────────────────────────────────────────────────
class _BottomNav extends StatelessWidget {
  final int currentIndex;
  final ValueChanged<int> onTap;

  const _BottomNav({required this.currentIndex, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 70,
      decoration: BoxDecoration(
        color: AppColors.white,
        boxShadow: [
          BoxShadow(
              color: Colors.black.withOpacity(0.08),
              blurRadius: 12,
              offset: const Offset(0, -2)),
        ],
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          // ── Home ──
          _navItem(context, Icons.home, 'Home', 0),

          // ── Location ──
          _navItem(context, Icons.location_on_outlined, '', 1),

          // ── Center + FAB ──
          GestureDetector(
            onTap: () => Navigator.pushNamed(context, '/createjob'),
            child: Container(
              width: 52,
              height: 52,
              decoration: const BoxDecoration(
                color: AppColors.orange,
                shape: BoxShape.circle,
              ),
              child: const Icon(Icons.add, color: AppColors.white, size: 28),
            ),
          ),

          // ── Truck → Active Jobs ──
          GestureDetector(
            onTap: () => Navigator.pushNamed(context, '/active-jobs'),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  Icons.local_shipping_outlined,
                  size: 26,
                  color: currentIndex == 3
                      ? AppColors.orange
                      : AppColors.greyText,
                ),
              ],
            ),
          ),

          // ── Profile ──
          _navItem(context, Icons.person_outline, '', 4),
        ],
      ),
    );
  }

  Widget _navItem(BuildContext context, IconData icon, String label, int index) {
    final isActive = currentIndex == index;
    return GestureDetector(
      onTap: () => onTap(index),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(icon,
              size: 26,
              color: isActive ? AppColors.orange : AppColors.greyText),
          if (label.isNotEmpty)
            Text(
              label,
              style: TextStyle(
                fontSize: 10,
                color: isActive ? AppColors.orange : AppColors.greyText,
                fontWeight: FontWeight.w600,
              ),
            ),
        ],
      ),
    );
  }
}

// ── Accueil Tab ──────────────────────────────────────────────────────────────
class _AccueilTab extends StatelessWidget {
  final User user;
  const _AccueilTab({required this.user});

  @override
  Widget build(BuildContext context) {
    final topHeight = MediaQuery.of(context).size.height * 0.45;

    return Scaffold(
      backgroundColor: AppColors.white,
      body: Column(
        children: [
          // ── TOP SECTION with port image ──────────────────────────────
          SizedBox(
            height: topHeight,
            child: Stack(
              children: [
                Positioned.fill(
                  child: Image.asset('assets/port.jpg', fit: BoxFit.cover),
                ),
                Positioned.fill(
                  child: Container(color: Colors.black.withOpacity(0.5)),
                ),
                SafeArea(
                  child: Column(
                    children: [
                      // ── AppBar ──
                      Padding(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 16, vertical: 8),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text(
                              'Home',
                              style: TextStyle(
                                color: AppColors.white,
                                fontSize: 20,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                            Row(
                              children: [
                                IconButton(
                                  icon: const Icon(
                                      Icons.notifications_outlined,
                                      color: AppColors.white),
                                  onPressed: () {},
                                ),
                                IconButton(
                                  icon: const Icon(Icons.settings_outlined,
                                      color: AppColors.white),
                                  onPressed: () {},
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),

                      // ── Avatar + Welcome ──
                      const SizedBox(height: 4),
                      CircleAvatar(
                        radius: 36,
                        backgroundColor: Colors.white.withOpacity(0.2),
                        child: const Icon(Icons.person,
                            color: AppColors.white, size: 40),
                      ),
                      const SizedBox(height: 6),
                      const Text('Welcome back',
                          style:
                          TextStyle(color: Colors.white70, fontSize: 13)),
                      Text(
                        user.name,
                        style: const TextStyle(
                          color: AppColors.white,
                          fontSize: 18,
                          fontWeight: FontWeight.w800,
                        ),
                      ),

                      const SizedBox(height: 14),

                      // ── Your importers label + Full list button ──
                      Padding(
                        padding:
                        const EdgeInsets.symmetric(horizontal: 16),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text(
                              'Your importers',
                              style: TextStyle(
                                color: AppColors.white,
                                fontWeight: FontWeight.w800,
                                fontStyle: FontStyle.italic,
                                fontSize: 15,
                              ),
                            ),
                            GestureDetector(
                              onTap: () => Navigator.pushNamed(
                                  context, '/importers'),
                              child: Container(
                                padding: const EdgeInsets.symmetric(
                                    horizontal: 10, vertical: 4),
                                decoration: BoxDecoration(
                                  color: Colors.white.withOpacity(0.2),
                                  borderRadius: BorderRadius.circular(20),
                                  border:
                                  Border.all(color: Colors.white38),
                                ),
                                child: const Row(
                                  children: [
                                    Text('Full list',
                                        style: TextStyle(
                                            color: AppColors.white,
                                            fontSize: 11,
                                            fontWeight: FontWeight.w600)),
                                    SizedBox(width: 4),
                                    Icon(Icons.arrow_forward,
                                        color: AppColors.white, size: 12),
                                  ],
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 10),

                      // ── Importer cards ──
                      Padding(
                        padding:
                        const EdgeInsets.symmetric(horizontal: 16),
                        child: SingleChildScrollView(
                          scrollDirection: Axis.horizontal,
                          child: Row(
                            children: [
                              _importerCard(
                                  'Touati mohamed', '0550694097'),
                              const SizedBox(width: 10),
                              _importerCard('Saidi ahmed', '0658941520'),
                            ],
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          // ── BOTTOM WHITE SECTION ─────────────────────────────────────
          Expanded(
            child: Container(
              color: AppColors.white,
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // ── "My Jobs" quick access row ──────────────────────
                    Row(
                      children: [
                        Expanded(
                          child: GestureDetector(
                            onTap: () => Navigator.pushNamed(
                                context, '/active-jobs'),
                            child: Container(
                              padding: const EdgeInsets.symmetric(
                                  vertical: 14),
                              decoration: BoxDecoration(
                                color: AppColors.orange,
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: const Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Icon(Icons.local_shipping_outlined,
                                      color: AppColors.white, size: 18),
                                  SizedBox(width: 8),
                                  Text('Active Jobs',
                                      style: TextStyle(
                                          color: AppColors.white,
                                          fontWeight: FontWeight.w700,
                                          fontSize: 13)),
                                ],
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: GestureDetector(
                            onTap: () => Navigator.pushNamed(
                                context, '/jobs-history'),
                            child: Container(
                              padding: const EdgeInsets.symmetric(
                                  vertical: 14),
                              decoration: BoxDecoration(
                                color: AppColors.navy,
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: const Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Icon(Icons.history,
                                      color: AppColors.white, size: 18),
                                  SizedBox(width: 8),
                                  Text('Jobs History',
                                      style: TextStyle(
                                          color: AppColors.white,
                                          fontWeight: FontWeight.w700,
                                          fontSize: 13)),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 20),

                    // ── Rebook a ride ───────────────────────────────────
                    const Text(
                      'Rebook a ride',
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w800,
                        color: AppColors.navy,
                      ),
                    ),
                    const SizedBox(height: 12),
                    _rebookCard(
                      from: 'Port of Algiers',
                      to: 'Dar elbaida',
                      date: 'Dec 04,2025 01:59 PM',
                    ),
                    const SizedBox(height: 10),
                    _rebookCard(
                      from: 'Port of Algiers',
                      to: 'Bab ezzouar',
                      date: 'Sept 10,2025 11:02 AM',
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  static Widget _importerCard(String name, String phone) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.18),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.white24),
      ),
      child: Row(
        children: [
          CircleAvatar(
            radius: 16,
            backgroundColor: Colors.white.withOpacity(0.25),
            child: const Icon(Icons.person,
                color: AppColors.white, size: 18),
          ),
          const SizedBox(width: 8),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(name,
                  style: const TextStyle(
                      color: AppColors.white,
                      fontWeight: FontWeight.w700,
                      fontSize: 12)),
              Row(
                children: [
                  const Icon(Icons.phone,
                      color: Colors.white70, size: 11),
                  const SizedBox(width: 3),
                  Text(phone,
                      style: const TextStyle(
                          color: Colors.white70, fontSize: 11)),
                ],
              ),
            ],
          ),
        ],
      ),
    );
  }

  static Widget _rebookCard({
    required String from,
    required String to,
    required String date,
  }) {
    return Container(
      padding:
      const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      decoration: BoxDecoration(
        color: AppColors.grey,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.radio_button_unchecked,
                  size: 14, color: AppColors.orange),
              const SizedBox(width: 8),
              Text(from,
                  style: const TextStyle(
                      fontWeight: FontWeight.w600,
                      fontSize: 14,
                      color: AppColors.navy)),
              const Spacer(),
              Container(
                padding: const EdgeInsets.all(6),
                decoration: BoxDecoration(
                  color: AppColors.white,
                  shape: BoxShape.circle,
                  boxShadow: [
                    BoxShadow(
                        color: Colors.black.withOpacity(0.06),
                        blurRadius: 4)
                  ],
                ),
                child: const Icon(Icons.refresh,
                    size: 14, color: AppColors.orange),
              ),
            ],
          ),
          Padding(
            padding: const EdgeInsets.only(left: 6),
            child: Container(
                width: 2,
                height: 16,
                color: AppColors.greyText.withOpacity(0.3)),
          ),
          Row(
            children: [
              const Icon(Icons.radio_button_unchecked,
                  size: 14, color: AppColors.greyText),
              const SizedBox(width: 8),
              Text(to,
                  style: const TextStyle(
                      fontSize: 13, color: AppColors.greyText)),
            ],
          ),
          const SizedBox(height: 6),
          Text(date,
              style: const TextStyle(
                  fontSize: 11, color: AppColors.greyText)),
        ],
      ),
    );
  }
}