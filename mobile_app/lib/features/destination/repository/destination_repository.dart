import '../../../services/api_service.dart';
import '../api_provider/destination_api_provider.dart';

class DestinationRepository {
  final DestinationApiProvider apiProvider;

  DestinationRepository(ApiService api) : apiProvider = DestinationApiProvider(api);

  Future<dynamic> loadDestinations({
    String? search,
    String? region,
    String? difficulty,
  }) =>
      apiProvider.destinations(
        search: search,
        region: region,
        difficulty: difficulty,
      );

  Future<Map<String, dynamic>> loadDestination(int id) =>
      apiProvider.destination(id);

  Future<List<dynamic>> loadRoutes(int destinationId) =>
      apiProvider.routes(destinationId);
}
