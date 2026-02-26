import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'screens/splash_page.dart';
import 'screens/sign_in_page.dart';       // CREATE ACCOUNT page
import 'screens/sign_up_page.dart';       // LOGIN page
import 'screens/home_page.dart';
import 'screens/profil_transitaire_page.dart';
import 'screens/creation_job_page.dart';
import 'screens/importers_list_page.dart';
import 'screens/add_importers_page.dart';
import 'models/user.dart';
import 'screens/active_job_page.dart';
import 'screens/jobs_history_page.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(statusBarColor: Colors.transparent),
  );
  runApp(const LogiTransApp());
}

class AppColors {
  static const navy        = Color(0xFF1A2B4A);
  static const orange      = Color(0xFFE8741A);
  static const orangeLight = Color(0xFFF59340);
  static const white       = Color(0xFFFFFFFF);
  static const grey        = Color(0xFFF5F5F5);
  static const greyText    = Color(0xFF8A8FA3);
  static const darkText    = Color(0xFF1A2B4A);
  static const inputBorder = Color(0xFFE0E4ED);
  static const success     = Color(0xFF2ECC71);
}

class LogiTransApp extends StatelessWidget {
  const LogiTransApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'LOGI-TRANS',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        fontFamily: 'Roboto',
        colorScheme: ColorScheme.fromSeed(seedColor: AppColors.orange),
        scaffoldBackgroundColor: AppColors.white,
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: AppColors.white,
          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.inputBorder),
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.inputBorder),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: const BorderSide(color: AppColors.orange, width: 1.5),
          ),
          hintStyle: const TextStyle(color: AppColors.greyText, fontSize: 14),
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            backgroundColor: AppColors.orange,
            foregroundColor: AppColors.white,
            minimumSize: const Size(double.infinity, 50),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
            ),
            elevation: 0,
          ),
        ),
      ),
      initialRoute: '/splash',
      routes: {
        '/splash':       (_) => const SplashPage(),
        '/signup':       (_) => const SignUpPage(),     // LOGIN page
        '/signin':       (_) => const SignInPage(),     // CREATE ACCOUNT page
        '/home':         (_) => HomePage(user: User(name: 'Omar Belmiloud', port: 'Port of Algiers')),
        '/profile':      (_) => const ProfilTransitairePage(),
        '/createjob':    (_) => const CreationJobPage(),
        '/importers':    (_) => const ImportersListPage(),
        '/add-importer': (_) => const AddImporterPage(),
        '/active-jobs':  (_) => const ActiveJobPage(),
        '/jobs-history': (_) => const JobsHistoryPage(),
      },
    );
  }
}