import 'package:flutter/material.dart';
import '../main.dart'; // AppColors

class SignInPage extends StatefulWidget {
  const SignInPage({super.key});

  @override
  State<SignInPage> createState() => _SignInPageState();
}

class _SignInPageState extends State<SignInPage> {
  final _formKey = GlobalKey<FormState>();

  final _firstNameController    = TextEditingController();
  final _lastNameController     = TextEditingController();
  final _emailController        = TextEditingController();
  final _phoneController        = TextEditingController();
  final _registrationController = TextEditingController();
  final _passwordController     = TextEditingController();
  final _confirmPasswordController = TextEditingController();

  bool _obscurePassword        = true;
  bool _obscureConfirmPassword = true;
  bool _agreedToTerms          = false;

  @override
  void dispose() {
    _firstNameController.dispose();
    _lastNameController.dispose();
    _emailController.dispose();
    _phoneController.dispose();
    _registrationController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  // ── Build ──────────────────────────────────────────────────────────────
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          // Background image
          Positioned.fill(
            child: Image.asset(
              'assets/port.jpg',
              fit: BoxFit.cover,
              alignment: Alignment.bottomCenter,
            ),
          ),

          // Dark navy overlay
          Positioned.fill(
            child: Container(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    AppColors.navy.withOpacity(0.75),
                    AppColors.navy.withOpacity(0.55),
                    AppColors.navy.withOpacity(0.68),
                  ],
                ),
              ),
            ),
          ),

          // Orange warm glow at bottom
          Positioned(
            bottom: 0, left: 0, right: 0,
            height: 200,
            child: Container(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.bottomCenter,
                  end: Alignment.topCenter,
                  colors: [
                    AppColors.orange.withOpacity(0.25),
                    Colors.transparent,
                  ],
                ),
              ),
            ),
          ),

          // Content
          SafeArea(
            child: Column(
              children: [
                _buildHeader(context),
                Expanded(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.symmetric(
                        horizontal: 20, vertical: 18),
                    child: Form(
                      key: _formKey,
                      child: Column(
                        children: [
                          _buildInput(
                            controller: _firstNameController,
                            hint: 'First name',
                            required: true,
                          ),
                          const SizedBox(height: 11),
                          _buildInput(
                            controller: _lastNameController,
                            hint: 'Last name',
                            required: true,
                          ),
                          const SizedBox(height: 11),
                          _buildInput(
                            controller: _emailController,
                            hint: 'E-mail',
                            required: true,
                            keyboardType: TextInputType.emailAddress,
                          ),
                          const SizedBox(height: 11),
                          _buildPhoneInput(),
                          const SizedBox(height: 11),
                          _buildInput(
                            controller: _registrationController,
                            hint: 'Registration number',
                            required: true,
                          ),
                          const SizedBox(height: 11),
                          _buildPasswordInput(
                            controller: _passwordController,
                            hint: 'Enter password',
                            obscure: _obscurePassword,
                            onToggle: () => setState(
                                    () => _obscurePassword = !_obscurePassword),
                          ),
                          const SizedBox(height: 11),
                          _buildPasswordInput(
                            controller: _confirmPasswordController,
                            hint: 'Confirm your password',
                            obscure: _obscureConfirmPassword,
                            onToggle: () => setState(
                                    () => _obscureConfirmPassword =
                                !_obscureConfirmPassword),
                          ),
                          const SizedBox(height: 16),
                          _buildTermsRow(),
                          const SizedBox(height: 20),
                          _buildCreateButton(),
                          const SizedBox(height: 16),

                          // Already have an account?
                          Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Text(
                                'Already have an account? ',
                                style: TextStyle(
                                  color: Colors.white.withOpacity(0.7),
                                  fontSize: 13,
                                ),
                              ),
                              GestureDetector(
                                onTap: () =>
                                    Navigator.pushReplacementNamed(
                                        context, '/signup'),
                                child: const Text(
                                  'Log in',
                                  style: TextStyle(
                                    color: AppColors.orangeLight,
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600,
                                  ),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 20),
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

  // ── Header ─────────────────────────────────────────────────────────────
  Widget _buildHeader(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
      decoration: BoxDecoration(
        color: AppColors.navy.withOpacity(0.82),
        border: Border(
          bottom: BorderSide(color: Colors.white.withOpacity(0.1)),
        ),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          const Text(
            'Create your account',
            style: TextStyle(
              color: AppColors.white,
              fontSize: 17,
              fontWeight: FontWeight.w700,
              letterSpacing: 0.3,
            ),
          ),
          Container(
            padding:
            const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.12),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(
                  color: Colors.white.withOpacity(0.25)),
            ),
            child: const Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text('🇬🇧', style: TextStyle(fontSize: 14)),
                SizedBox(width: 5),
                Text('Eng',
                    style:
                    TextStyle(color: Colors.white, fontSize: 12)),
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

  // ── Plain text input ───────────────────────────────────────────────────
  Widget _buildInput({
    required TextEditingController controller,
    required String hint,
    bool required = false,
    TextInputType keyboardType = TextInputType.text,
  }) {
    return TextFormField(
      controller: controller,
      keyboardType: keyboardType,
      style: const TextStyle(
          fontSize: 14, color: AppColors.darkText),
      decoration: InputDecoration(
        hintText: required ? '$hint *' : hint,
        // inherits theme decoration from main.dart
      ),
      validator: required
          ? (v) => (v == null || v.trim().isEmpty)
          ? 'This field is required'
          : null
          : null,
    );
  }

  // ── Phone input ────────────────────────────────────────────────────────
  Widget _buildPhoneInput() {
    return Container(
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.inputBorder),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.symmetric(
                horizontal: 12, vertical: 15),
            decoration: BoxDecoration(
              border: Border(
                right: BorderSide(
                    color: AppColors.inputBorder),
              ),
            ),
            child: const Row(
              children: [
                Icon(Icons.phone,
                    size: 15, color: AppColors.greyText),
                SizedBox(width: 6),
                Text(
                  '+213',
                  style: TextStyle(
                      fontSize: 13,
                      color: AppColors.darkText,
                      fontWeight: FontWeight.w500),
                ),
              ],
            ),
          ),
          Expanded(
            child: TextFormField(
              controller: _phoneController,
              keyboardType: TextInputType.phone,
              style: const TextStyle(
                  fontSize: 14, color: AppColors.darkText),
              decoration: const InputDecoration(
                hintText: 'Phone number *',
                border: InputBorder.none,
                enabledBorder: InputBorder.none,
                focusedBorder: InputBorder.none,
                contentPadding: EdgeInsets.symmetric(
                    horizontal: 12, vertical: 14),
              ),
              validator: (v) =>
              (v == null || v.trim().isEmpty)
                  ? 'Phone number is required'
                  : null,
            ),
          ),
        ],
      ),
    );
  }

  // ── Password input ─────────────────────────────────────────────────────
  Widget _buildPasswordInput({
    required TextEditingController controller,
    required String hint,
    required bool obscure,
    required VoidCallback onToggle,
  }) {
    return TextFormField(
      controller: controller,
      obscureText: obscure,
      style: const TextStyle(
          fontSize: 14, color: AppColors.darkText),
      decoration: InputDecoration(
        hintText: '$hint *',
        prefixIcon: const Icon(Icons.lock_outline,
            size: 18, color: AppColors.greyText),
        suffixIcon: IconButton(
          onPressed: onToggle,
          icon: Icon(
            obscure
                ? Icons.visibility_off_outlined
                : Icons.visibility_outlined,
            size: 18,
            color: AppColors.greyText,
          ),
        ),
      ),
      validator: (v) {
        if (v == null || v.isEmpty) return 'This field is required';
        if (v.length < 6) return 'Minimum 6 characters';
        return null;
      },
    );
  }

  // ── Terms row ──────────────────────────────────────────────────────────
  Widget _buildTermsRow() {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          width: 22,
          height: 22,
          child: Checkbox(
            value: _agreedToTerms,
            onChanged: (v) =>
                setState(() => _agreedToTerms = v ?? false),
            activeColor: AppColors.orange,
            side: BorderSide(
                color: Colors.white.withOpacity(0.6), width: 1.5),
            shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(4)),
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: RichText(
            text: TextSpan(
              style: TextStyle(
                  fontSize: 12,
                  color: Colors.white.withOpacity(0.75),
                  height: 1.5),
              children: const [
                TextSpan(
                    text: 'I have read and agreed with the '),
                TextSpan(
                  text: 'Privacy policy',
                  style: TextStyle(
                      color: AppColors.orangeLight,
                      fontWeight: FontWeight.w600),
                ),
                TextSpan(text: ' and '),
                TextSpan(
                  text: 'Terms & Conditions',
                  style: TextStyle(
                      color: AppColors.orangeLight,
                      fontWeight: FontWeight.w600),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  // ── Create button ──────────────────────────────────────────────────────
  Widget _buildCreateButton() {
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
            blurRadius: 20,
            offset: const Offset(0, 6),
          ),
        ],
      ),
      child: ElevatedButton(
        onPressed: _handleCreate,
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.transparent,
          shadowColor: Colors.transparent,
          minimumSize: const Size(double.infinity, 50),
          shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12)),
        ),
        child: const Text(
          'Create',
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
  void _handleCreate() {
    if (!_formKey.currentState!.validate()) return;

    if (!_agreedToTerms) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content:
          Text('Please accept the Terms & Conditions'),
          backgroundColor: AppColors.orange,
        ),
      );
      return;
    }

    if (_passwordController.text !=
        _confirmPasswordController.text) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Passwords do not match'),
          backgroundColor: Colors.redAccent,
        ),
      );
      return;
    }

    // TODO: call your API / auth logic here
    // On success, navigate:
    Navigator.pushReplacementNamed(context, '/home');
  }
}