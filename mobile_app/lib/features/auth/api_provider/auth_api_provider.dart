import '../../../services/api_service.dart';

class AuthApiProvider {
  final ApiService api;

  AuthApiProvider(this.api);

  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final response = await api.post<Map<String, dynamic>>(
      '/auth/login/',
      data: {'email': email, 'password': password},
    );
    return response.data ?? {};
  }

  Future<Map<String, dynamic>> me() async {
    final response = await api.get<Map<String, dynamic>>('/auth/me/');
    return response.data ?? {};
  }

  Future<void> logout() => api.post<void>('/auth/logout/');

  Future<Map<String, dynamic>> register({
    required String email,
    required String fullName,
    required String password,
    required String passwordConfirm,
  }) async {
    final response = await api.post<Map<String, dynamic>>(
      '/auth/register/',
      data: {
        'email': email,
        'full_name': fullName,
        'password': password,
        'password_confirm': passwordConfirm,
      },
    );
    return response.data ?? {};
  }

  Future<Map<String, dynamic>> profile({
    required Map<String, dynamic> data,
  }) async {
    final response = await api.patch<Map<String, dynamic>>(
      '/auth/profile/',
      data: data,
    );
    return response.data ?? {};
  }
}
