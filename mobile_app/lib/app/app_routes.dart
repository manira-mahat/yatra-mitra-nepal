import 'package:go_router/go_router.dart';

import '../features/auth/providers/auth_provider.dart';
import '../features/auth/ui/login_screen.dart';
import '../features/home/ui/main_shell.dart';
import '../features/onboarding/ui/onboarding_screen.dart';
import '../features/auth/ui/register_screen.dart';

GoRouter createAppRouter(AuthProvider authProvider) {
  return GoRouter(
    initialLocation: '/onboarding',
    refreshListenable: authProvider,
    redirect: (context, state) {
      final isLoggingIn = state.matchedLocation == '/login';
      final isRegistering = state.matchedLocation == '/register';
      final isOnboarding = state.matchedLocation == '/onboarding';

      if (!authProvider.isInitialized) {
        return null;
      }
      if (!authProvider.isAuthenticated &&
          !isLoggingIn &&
          !isRegistering &&
          !isOnboarding) {
        return '/login';
      }
      if (authProvider.isAuthenticated && (isLoggingIn || isOnboarding)) {
        return '/';
      }
      return null;
    },
    routes: [
      GoRoute(
        path: '/onboarding',
        builder: (context, state) => const OnboardingScreen(),
      ),
      GoRoute(
        path: '/login',
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: '/register',
        builder: (context, state) => const RegisterScreen(),
      ),
      GoRoute(
        path: '/',
        builder: (context, state) => const MainShell(),
      ),
    ],
  );
}
