import '../../../services/api_service.dart';
import '../../../services/storage_service.dart';
import '../api_provider/auth_api_provider.dart';
import '../model/auth_session.dart';

class AuthRepository {
  final AuthApiProvider apiProvider;
  final StorageService storage;

  AuthRepository({
    required ApiService api,
    required this.storage,
  }) : apiProvider = AuthApiProvider(api);

  Future<AuthSession?> restoreSession() async {
    final token = await storage.readToken();
    if (token == null || token.isEmpty) return null;
    final user = await apiProvider.me();
    return AuthSession(token: token, user: user);
  }

  Future<AuthSession> login({
    required String email,
    required String password,
  }) async {
    final data = await apiProvider.login(email: email, password: password);
    final token = data['token'] as String;
    await storage.saveToken(token);
    return AuthSession(token: token, user: data['user'] as Map<String, dynamic>);
  }

  Future<void> logout() async {
    try {
      await apiProvider.logout();
    } finally {
      await storage.removeToken();
    }
  }

  Future<AuthSession> register({
    required String email,
    required String fullName,
    required String password,
    required String passwordConfirm,
  }) async {
    final data = await apiProvider.register(
      email: email,
      fullName: fullName,
      password: password,
      passwordConfirm: passwordConfirm,
    );
    final token = data['token'] as String;
    await storage.saveToken(token);
    return AuthSession(
      token: token,
      user: data['user'] as Map<String, dynamic>,
    );
  }

  Future<Map<String, dynamic>> updateProfile(
    Map<String, dynamic> data,
  ) =>
      apiProvider.profile(data: data);
}
