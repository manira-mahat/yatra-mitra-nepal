import '../../../services/api_service.dart';
import '../api_provider/profile_api_provider.dart';

class ProfileRepository {
  final ProfileApiProvider apiProvider;

  ProfileRepository(ApiService api) : apiProvider = ProfileApiProvider(api);

  Future<Map<String, dynamic>> load() => apiProvider.me();
}
