import 'package:flutter/material.dart';
import '../main.dart'; // AppColors

class ProfilTransitairePage extends StatelessWidget {
  /// [isEmbedded] = true quand la page est affichée dans la bottom nav
  /// (pas de AppBar propre, on ajoute juste un padding en haut)
  final bool isEmbedded;

  const ProfilTransitairePage({super.key, this.isEmbedded = false});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.grey,
      appBar: isEmbedded
          ? null
          : AppBar(
        backgroundColor: AppColors.navy,
        elevation: 0,
        title: const Text(
          'Mon Profil',
          style: TextStyle(
              color: AppColors.white, fontWeight: FontWeight.w700),
        ),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back, color: AppColors.white),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: SingleChildScrollView(
        child: Column(
          children: [
            // ── En-tête profil ──
            Container(
              width: double.infinity,
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  colors: [Color(0xFF1A2B4A), Color(0xFF243656)],
                ),
              ),
              padding: EdgeInsets.only(
                top: isEmbedded ? 48 : 32,
                bottom: 32,
                left: 24,
                right: 24,
              ),
              child: Column(
                children: [
                  // Avatar avec initiales
                  CircleAvatar(
                    radius: 44,
                    backgroundColor: AppColors.orange.withOpacity(0.2),
                    child: const Text(
                      'OB',
                      style: TextStyle(
                        color: AppColors.orange,
                        fontSize: 30,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  const Text(
                    'Omar Belmloud',
                    style: TextStyle(
                      color: AppColors.white,
                      fontSize: 20,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 4),
                  const Text(
                    'omarbemloud22147@gmail.com',
                    style: TextStyle(color: Colors.white60, fontSize: 13),
                  ),
                  const SizedBox(height: 10),
                  // Badge rôle
                  Container(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 14, vertical: 5),
                    decoration: BoxDecoration(
                      color: AppColors.orange,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: const Text(
                      'Transitaire',
                      style: TextStyle(
                          color: Colors.white,
                          fontSize: 13,
                          fontWeight: FontWeight.w600),
                    ),
                  ),
                ],
              ),
            ),

            // ── Statistiques ──
            Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  _statCard('12', 'Jobs actifs'),
                  const SizedBox(width: 12),
                  _statCard('47', 'Terminés'),
                  const SizedBox(width: 12),
                  _statCard('4.8', 'Note ★'),
                ],
              ),
            ),

            // ── Menu principal ──
            _menuCard(
              children: [
                _menuTile(
                  icon: Icons.person_outline,
                  label: 'Informations personnelles',
                  onTap: () {},
                ),
                _divider(),
                _menuTile(
                  icon: Icons.settings_outlined,
                  label: 'Paramètres',
                  onTap: () {},
                ),
                _divider(),
                _menuTile(
                  icon: Icons.mail_outline,
                  label: 'Nous contacter',
                  onTap: () {},
                ),
                _divider(),
                _menuTile(
                  icon: Icons.description_outlined,
                  label: 'Conditions générales',
                  onTap: () {},
                ),
                _divider(),
                _menuTile(
                  icon: Icons.lock_outline,
                  label: 'Politique de confidentialité',
                  onTap: () {},
                ),
              ],
            ),

            const SizedBox(height: 12),

            // ── Déconnexion ──
            _menuCard(
              children: [
                _menuTile(
                  icon: Icons.logout,
                  label: 'Se déconnecter',
                  iconColor: Colors.red,
                  labelColor: Colors.red,
                  onTap: () =>
                      Navigator.pushReplacementNamed(context, '/signin'),
                ),
              ],
            ),

            const SizedBox(height: 32),
          ],
        ),
      ),
    );
  }

  // ── Widgets helpers ──

  static Widget _statCard(String value, String label) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 16),
        decoration: BoxDecoration(
          color: AppColors.white,
          borderRadius: BorderRadius.circular(12),
          boxShadow: [
            BoxShadow(
                color: Colors.black.withOpacity(0.05),
                blurRadius: 8,
                offset: const Offset(0, 2)),
          ],
        ),
        child: Column(
          children: [
            Text(
              value,
              style: const TextStyle(
                fontSize: 22,
                fontWeight: FontWeight.w800,
                color: AppColors.orange,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: const TextStyle(fontSize: 11, color: AppColors.greyText),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  static Widget _menuCard({required List<Widget> children}) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Container(
        decoration: BoxDecoration(
          color: AppColors.white,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [
            BoxShadow(
                color: Colors.black.withOpacity(0.05),
                blurRadius: 8,
                offset: const Offset(0, 2)),
          ],
        ),
        child: Column(children: children),
      ),
    );
  }

  static Widget _menuTile({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
    Color iconColor = AppColors.navy,
    Color labelColor = AppColors.darkText,
  }) {
    return ListTile(
      leading: Icon(icon, color: iconColor, size: 22),
      title: Text(
        label,
        style: TextStyle(
            color: labelColor, fontSize: 15, fontWeight: FontWeight.w500),
      ),
      trailing: const Icon(Icons.chevron_right,
          color: AppColors.greyText, size: 20),
      onTap: onTap,
    );
  }

  static Widget _divider() => const Divider(
    height: 1,
    indent: 56,
    endIndent: 16,
    color: AppColors.inputBorder,
  );
}