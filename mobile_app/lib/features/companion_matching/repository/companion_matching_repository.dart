import '../../../services/api_service.dart';
import '../api_provider/companion_matching_api_provider.dart';

class CompanionMatchingRepository {
  final CompanionMatchingApiProvider apiProvider;

  CompanionMatchingRepository(ApiService api)
      : apiProvider = CompanionMatchingApiProvider(api);

  Future<List<Map<String, dynamic>>> load() => apiProvider.list();
}
