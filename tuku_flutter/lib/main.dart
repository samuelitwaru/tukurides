import 'package:flutter/material.dart';
import 'features/auth/screens/passenger_signin_screen.dart';
import 'package:flutter/material.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

Future<void> main() async {
  await Supabase.initialize(
    url: 'https://hwgqecvhgfkataatfkjh.supabase.co',
    anonKey: 'sb_publishable_imiOKQGrUo4qjVNUy_L5sw_jfa4NwuJ',
  );
  runApp(TukuApp());
}

class TukuApp extends StatelessWidget {
  const TukuApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'TukuRides',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF1A6B3C)),
        useMaterial3: true,
        inputDecorationTheme: InputDecorationTheme(
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 16,
            vertical: 14,
          ),
        ),
      ),
      home: const PassengerSigninScreen(),
    );
  }
}
