import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:provider/provider.dart';
import 'screens/dashboard_screen.dart';
import 'services/database_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // Note: For web, Firebase requires the options parameter which is typically
  // generated using 'flutterfire configure'. Using a try-catch for now so the app
  // Initialize Firebase using the provided web configuration
  try {
    await Firebase.initializeApp(
      options: const FirebaseOptions(
        apiKey: "AIzaSyAu6XisR2Znu95zrISozo69d7WBVmggUqw",
        authDomain: "vayu-logistics-2026.firebaseapp.com",
        databaseURL: "https://vayu-logistics-2026-default-rtdb.asia-southeast1.firebasedatabase.app",
        projectId: "vayu-logistics-2026",
        storageBucket: "vayu-logistics-2026.firebasestorage.app",
        messagingSenderId: "989018738405",
        appId: "1:989018738405:web:9fa0a7cb6e428a41630e0c",
        measurementId: "G-43RKT7EHSX",
      ),
    );
  } catch (e) {
    debugPrint("Firebase initialization failed or missing options: $e");
  }

  runApp(
    ChangeNotifierProvider(
      create: (context) => DatabaseService(),
      child: const VayuApp(),
    ),
  );
}

class VayuApp extends StatelessWidget {
  const VayuApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VAYU Command Center',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF1E2128), // Deep grey/blue surface
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF15171C), // Darker appbar for depth
          elevation: 2,
        ),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF00FFCC), // Neon cyan accent
          secondary: Color(0xFF00E5FF),
          surface: Color(0xFF262A33),
        ),
        useMaterial3: true,
      ),
      home: const DashboardScreen(),
    );
  }
}
