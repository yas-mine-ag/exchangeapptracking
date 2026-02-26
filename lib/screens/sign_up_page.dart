import 'package:flutter/material.dart';
import '../main.dart'; // AppColors

class SignUpPage extends StatefulWidget {
  const SignUpPage({super.key});

  @override
  State<SignUpPage> createState() => _SignUpPageState();
}

class _SignUpPageState extends State<SignUpPage> {
  final _formKey               = GlobalKey<FormState>();
  final _usernameController    = TextEditingController();
  final _passwordController    = TextEditingController();
  bool  _obscurePassword       = true;

  @override
  void dispose() {
    _usernameController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  // ── Build ──────────────────────────────────────────────────────────────
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          // ── Background image ──────────────────────────────────────────
          Positioned.fill(
            child: Image.asset(
              'assets/port.jpg',
              fit: BoxFit.cover,
              alignment: Alignment.center,
            ),
          ),

          // ── Subtle dark overlay (keep image visible like screenshot) ──
          Positioned.fill(
            child: Container(
              color: Colors.black.withOpacity(0.18),
            ),
          ),

          // ── Content ───────────────────────────────────────────────────
          SafeArea(
            child: Column(
              children: [
                _buildTopBar(),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: Form(
                      key: _formKey,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const SizedBox(height: 16),

                          // "Login here" title
                          const Text(
                            'Login here',
                            style: TextStyle(
                              color: AppColors.white,
                              fontSize: 26,
                              fontWeight: FontWeight.w700,
                              fontStyle: FontStyle.italic,
                              letterSpacing: 0.3,
                              shadows: [
                                Shadow(
                                  color: Colors.black45,
                                  blurRadius: 6,
                                  offset: Offset(0, 2),
                                ),
                              ],
                            ),
                          ),

                          const Spacer(),

                          // ── Username field ────────────────────────────
                          _buildLabel('User name'),
                          const SizedBox(height: 6),
                          TextFormField(
                            controller: _usernameController,
                            style: const TextStyle(
                                fontSize: 14, color: AppColors.darkText),
                            decoration: const InputDecoration(
                              hintText: 'Enter User name',
                            ),
                            validator: (v) =>
                            (v == null || v.trim().isEmpty)
                                ? 'Please enter your username'
                                : null,
                          ),

                          const SizedBox(height: 16),

                          // ── Password field ────────────────────────────
                          _buildLabel('Password'),
                          const SizedBox(height: 6),
                          TextFormField(
                            controller: _passwordController,
                            obscureText: _obscurePassword,
                            style: const TextStyle(
                                fontSize: 14, color: AppColors.darkText),
                            decoration: InputDecoration(
                              hintText: 'Enter password',
                              prefixIcon: const Icon(
                                Icons.lock_outline,
                                size: 18,
                                color: AppColors.greyText,
                              ),
                              suffixIcon: IconButton(
                                onPressed: () => setState(() =>
                                _obscurePassword = !_obscurePassword),
                                icon: Icon(
                                  _obscurePassword
                                      ? Icons.visibility_off_outlined
                                      : Icons.visibility_outlined,
                                  size: 18,
                                  color: AppColors.greyText,
                                ),
                              ),
                            ),
                            validator: (v) =>
                            (v == null || v.isEmpty)
                                ? 'Please enter your password'
                                : null,
                          ),

                          const SizedBox(height: 28),

                          // ── Login button ──────────────────────────────
                          _buildLoginButton(),

                          const SizedBox(height: 18),

                          // ── Create Account link ───────────────────────
                          Center(
                            child: GestureDetector(
                              onTap: () => Navigator.pushReplacementNamed(
                                  context, '/signin'),
                              child: const Text(
                                'Create Account',
                                style: TextStyle(
                                  color: AppColors.white,
                                  fontSize: 14,
                                  fontWeight: FontWeight.w500,
                                  decoration: TextDecoration.underline,
                                  decorationColor: AppColors.white,
                                  shadows: [
                                    Shadow(
                                      color: Colors.black45,
                                      blurRadius: 4,
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ),

                          const Spacer(flex: 3),
                        ],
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

  // ── Top bar with language selector ────────────────────────────────────
  Widget _buildTopBar() {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.end,
        children: [
          Container(
            padding:
            const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
            decoration: BoxDecoration(
              color: Colors.black.withOpacity(0.35),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                  color: Colors.white.withOpacity(0.3)),
            ),
            child: const Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('🇬🇧', style: TextStyle(fontSize: 14)),
                SizedBox(width: 5),
                Text(
                  'Eng',
                  style: TextStyle(
                      color: Colors.white, fontSize: 12),
                ),
                SizedBox(width: 3),
                Icon(Icons.keyboard_arrow_down,
                    color: Colors.white, size: 16),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ── Field label ────────────────────────────────────────────────────────
  Widget _buildLabel(String text) {
    return Text(
      text,
      style: const TextStyle(
        color: AppColors.white,
        fontSize: 13,
        fontWeight: FontWeight.w600,
        shadows: [
          Shadow(color: Colors.black54, blurRadius: 4),
        ],
      ),
    );
  }

  // ── Login button ───────────────────────────────────────────────────────
  Widget _buildLoginButton() {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [AppColors.orange, AppColors.orangeLight],
        ),
        borderRadius: BorderRadius.circular(12),
        boxShadow: [
          BoxShadow(
            color: AppColors.orange.withOpacity(0.45),
            blurRadius: 16,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: ElevatedButton(
        onPressed: _handleLogin,
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.transparent,
          shadowColor: Colors.transparent,
          minimumSize: const Size(double.infinity, 50),
          shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12)),
        ),
        child: const Text(
          'Login',
          style: TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.w700,
            color: Colors.white,
            letterSpacing: 0.5,
          ),
        ),
      ),
    );
  }

  // ── Submit handler ─────────────────────────────────────────────────────
  void _handleLogin() {
    if (!_formKey.currentState!.validate()) return;

    // TODO: call your API / auth logic here
    // On success, navigate to home:
    Navigator.pushReplacementNamed(context, '/home');
  }
}