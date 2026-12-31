import '../../../services/api_service.dart';

class ProfileApiProvider {
  final ApiService api;

  ProfileApiProvider(this.api);

  Future<Map<String, dynamic>> me() async =>
      (await api.get<Map<String, dynamic>>('/auth/me/')).data ?? {};
}
