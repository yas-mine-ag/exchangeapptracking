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
          // ── Navy gradient background ──
          Container(
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: [Color(0xFF1A2B4A), Color(0xFF0D1A2E)],
              ),
            ),
          ),
          // ── Decorative grid ──
          Positioned.fill(
            child: Opacity(
              opacity: 0.15,
              child: CustomPaint(painter: _GridPainter()),
            ),
          ),
          // ── Content ──
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 32),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SizedBox(height: 50),

                  // ── LOGI-TRANS logo box ──
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    decoration: BoxDecoration(
                      border: Border.all(color: AppColors.orange, width: 2),
                      borderRadius: BorderRadius.circular(6),
                    ),
                    child: const Text(
                      'LOGI-TRANS',
                      style: TextStyle(
                        color: AppColors.white,
                        fontSize: 22,
                        fontWeight: FontWeight.w900,
                        letterSpacing: 3,
                      ),
                    ),
                  ),

                  const Spacer(),

                  // ── Truck illustration (white truck on dark bg) ──
                  Center(
                    child: Container(
                      width: 180,
                      height: 110,
                      decoration: BoxDecoration(
                        color: Colors.transparent,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          // Road line
                          Positioned(
                            bottom: 12,
                            left: 0,
                            right: 0,
                            child: Container(height: 2, color: Colors.white24),
                          ),
                          // Truck body
                          CustomPaint(
                            size: const Size(160, 90),
                            painter: _TruckPainter(),
                          ),
                        ],
                      ),
                    ),
                  ),

                  const SizedBox(height: 40),

                  // ── Slogan ──
                  const Text(
                    "S'implifiez vos sorties\nde port à travers\ntoute l'Algérie",
                    style: TextStyle(
                      color: AppColors.white,
                      fontSize: 22,
                      fontWeight: FontWeight.w700,
                      height: 1.4,
                    ),
                  ),

                  const SizedBox(height: 40),

                  // ── Start button ──
                  SizedBox(
                    width: double.infinity,
                    height: 52,
                    child: ElevatedButton(
                      onPressed: () => Navigator.pushReplacementNamed(context, '/signin'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.orange,
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      child: const Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            'Start',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                              color: AppColors.white,
                            ),
                          ),
                          SizedBox(width: 8),
                          Icon(Icons.arrow_forward, size: 20, color: AppColors.white),
                        ],
                      ),
                    ),
                  ),

                  const SizedBox(height: 48),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

// ── Grid painter ──
class _GridPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = Colors.white.withOpacity(0.3)
      ..strokeWidth = 0.5;
    for (double x = 0; x < size.width; x += 40) {
      canvas.drawLine(Offset(x, 0), Offset(x, size.height), paint);
    }
    for (double y = 0; y < size.height; y += 40) {
      canvas.drawLine(Offset(0, y), Offset(size.width, y), paint);
    }
  }

  @override
  bool shouldRepaint(_) => false;
}

// ── Truck painter (white truck illustration) ──
class _TruckPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = Colors.white
      ..style = PaintingStyle.fill;

    final orangePaint = Paint()
      ..color = const Color(0xFFE8741A)
      ..style = PaintingStyle.fill;

    // Truck body (cargo)
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(0, size.height * 0.2, size.width * 0.65, size.height * 0.5),
        const Radius.circular(4),
      ),
      paint,
    );

    // Truck cabin
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(size.width * 0.65, size.height * 0.3, size.width * 0.3, size.height * 0.4),
        const Radius.circular(6),
      ),
      paint,
    );

    // Cabin window
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(size.width * 0.68, size.height * 0.33, size.width * 0.22, size.height * 0.2),
        const Radius.circular(3),
      ),
      orangePaint,
    );

    // Wheels
    final wheelPaint = Paint()
      ..color = Colors.white
      ..style = PaintingStyle.fill;
    final wheelBorder = Paint()
      ..color = const Color(0xFF1A2B4A)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2;

    // Front wheel
    canvas.drawCircle(
      Offset(size.width * 0.78, size.height * 0.75),
      size.height * 0.1,
      wheelPaint,
    );
    canvas.drawCircle(
      Offset(size.width * 0.78, size.height * 0.75),
      size.height * 0.1,
      wheelBorder,
    );

    // Rear wheel
    canvas.drawCircle(
      Offset(size.width * 0.2, size.height * 0.75),
      size.height * 0.1,
      wheelPaint,
    );
    canvas.drawCircle(
      Offset(size.width * 0.2, size.height * 0.75),
      size.height * 0.1,
      wheelBorder,
    );

    // Second rear wheel
    canvas.drawCircle(
      Offset(size.width * 0.38, size.height * 0.75),
      size.height * 0.1,
      wheelPaint,
    );
    canvas.drawCircle(
      Offset(size.width * 0.38, size.height * 0.75),
      size.height * 0.1,
      wheelBorder,
    );
  }

  @override
  bool shouldRepaint(_) => false;
}