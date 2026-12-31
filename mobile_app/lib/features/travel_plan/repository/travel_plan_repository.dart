import '../../../services/api_service.dart';
import '../api_provider/travel_plan_api_provider.dart';

class TravelPlanRepository {
  final TravelPlanApiProvider apiProvider;

  TravelPlanRepository(ApiService api)
      : apiProvider = TravelPlanApiProvider(api);

  Future<dynamic> load() => apiProvider.list();
  Future<Map<String, dynamic>> create(Map<String, dynamic> data) =>
      apiProvider.create(data);
  Future<void> action(int id, String action) =>
      apiProvider.action(id, action);
}
