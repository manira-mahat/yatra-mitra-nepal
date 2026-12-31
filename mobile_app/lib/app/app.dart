import 'package:flutter/material.dart';

import '../config/theme/app_theme.dart';
import '../features/auth/providers/auth_provider.dart';
import 'app_routes.dart';

class YatraMitraApp extends StatelessWidget {
  final AuthProvider authProvider;

  const YatraMitraApp({super.key, required this.authProvider});

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'YatraMitra Nepal',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light,
      routerConfig: createAppRouter(authProvider),
    );
  }
}
