import '../../../services/api_service.dart';
import '../api_provider/itinerary_api_provider.dart';

class ItineraryRepository {
  final ItineraryApiProvider apiProvider;

  ItineraryRepository(ApiService api) : apiProvider = ItineraryApiProvider(api);

  Future<dynamic> load() => apiProvider.list();
  Future<Map<String, dynamic>> create(Map<String, dynamic> data) =>
      apiProvider.create(data);
  Future<Map<String, dynamic>> suggestStopOrder(
    int itineraryId,
    List<int> stopIds,
  ) =>
      apiProvider.suggestStopOrder(itineraryId, stopIds);
}
