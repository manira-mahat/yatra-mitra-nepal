import '../../../services/api_service.dart';

class ItineraryApiProvider {
  final ApiService api;

  ItineraryApiProvider(this.api);

  Future<dynamic> list() async =>
      (await api.get<dynamic>('/itineraries/')).data;

  Future<Map<String, dynamic>> create(Map<String, dynamic> data) async =>
      (await api.post<Map<String, dynamic>>('/itineraries/', data: data)).data ?? {};

  Future<Map<String, dynamic>> suggestStopOrder(
    int itineraryId,
    List<int> stopIds,
  ) async =>
      (await api.post<Map<String, dynamic>>(
        '/itineraries/$itineraryId/suggest-stop-order/',
        data: {'stop_ids': stopIds},
      )).data ?? {};
}
