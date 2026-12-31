import '../../../services/api_service.dart';

class CompanionMatchingApiProvider {
  final ApiService api;

  CompanionMatchingApiProvider(this.api);

  Future<List<Map<String, dynamic>>> list() async {
    final data = (await api.get<dynamic>('/matching/')).data;
    return data is List ? data.cast<Map<String, dynamic>>() : [];
  }
}
