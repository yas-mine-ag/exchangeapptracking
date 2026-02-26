import 'package:flutter/material.dart';
import '../main.dart'; // AppColors

class SplashPage extends StatelessWidget {
  const SplashPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ── Background: port.jpg ──────────────────────────────────────
          Image.asset('assets/port.jpg', fit: BoxFit.cover),

          // ── Dark overlay ──────────────────────────────────────────────
          Container(color: Colors.black.withOpacity(0.62)),

          // ── Content ───────────────────────────────────────────────────
          SafeArea(
            child: Column(
              children: [
                const SizedBox(height: 28),

                // ── LOGI-TRANS title ──────────────────────────────────
                const Text(
                  'LOGI-TRANS',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    color: AppColors.white,
                    fontSize: 30,
                    fontWeight: FontWeight.w900,
                    fontStyle: FontStyle.italic,
                    letterSpacing: 2,
                    shadows: [
                      Shadow(
                        color: Colors.black54,
                        blurRadius: 8,
                        offset: Offset(0, 2),
                      ),
                    ],
                  ),
                ),

                const Spacer(),

                // ── Truck image ───────────────────────────────────────
                Image.asset(
                  'assets/truck.png',
                  width: MediaQuery.of(context).size.width * 0.72,
                  fit: BoxFit.contain,
                ),

                const SizedBox(height: 32),

                // ── Slogan ─────────────────────────────────────────────
                const Padding(
                  padding: EdgeInsets.symmetric(horizontal: 32),
                  child: Text(
                    "S'implifierz vos sorties\nde port à travers\ntoute l'Algérie",
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: AppColors.white,
                      fontSize: 22,
                      fontWeight: FontWeight.w800,
                      fontStyle: FontStyle.italic,
                      height: 1.45,
                      shadows: [
                        Shadow(
                          color: Colors.black54,
                          blurRadius: 6,
                          offset: Offset(0, 2),
                        ),
                      ],
                    ),
                  ),
                ),

                const Spacer(),

                // ── Start button ───────────────────────────────────────
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 24),
                  child: SizedBox(
                    width: double.infinity,
                    height: 56,
                    child: ElevatedButton(
                      onPressed: () => Navigator.pushReplacementNamed(
                          context, '/signin'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.orange,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(30),
                        ),
                        elevation: 4,
                      ),
                      child: const Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            'Start',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.w800,
                              fontStyle: FontStyle.italic,
                              color: AppColors.white,
                              letterSpacing: 0.5,
                            ),
                          ),
                          SizedBox(width: 12),
                          Icon(Icons.arrow_forward,
                              size: 22, color: AppColors.white),
                        ],
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 48),
              ],
            ),
          ),
        ],
      ),
    );
  }
}