import '../../../services/api_service.dart';

class TravelPlanApiProvider {
  final ApiService api;

  TravelPlanApiProvider(this.api);

  Future<dynamic> list() async =>
      (await api.get<dynamic>('/travel-plans/')).data;
  Future<Map<String, dynamic>> create(Map<String, dynamic> data) async =>
      (await api.post<Map<String, dynamic>>('/travel-plans/', data: data)).data ?? {};
  Future<void> action(int id, String action) =>
      api.post<void>('/travel-plans/$id/$action/');
}
