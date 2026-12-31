import '../../../services/api_service.dart';

class DestinationApiProvider {
  final ApiService api;

  DestinationApiProvider(this.api);

  Future<dynamic> destinations({
    String? search,
    String? region,
    String? difficulty,
  }) async {
    final response = await api.get<dynamic>(
      '/destinations/',
      queryParameters: {
        if (search != null && search.isNotEmpty) 'search': search,
        if (region != null && region.isNotEmpty) 'region': region,
        if (difficulty != null && difficulty.isNotEmpty) 'difficulty': difficulty,
      },
    );
    return response.data;
  }

  Future<Map<String, dynamic>> destination(int id) async {
    final response = await api.get<Map<String, dynamic>>('/destinations/$id/');
    return response.data ?? {};
  }

  Future<List<dynamic>> routes(int destinationId) async {
    final response =
        await api.get<dynamic>('/destinations/$destinationId/routes/');
    return response.data is List ? response.data as List<dynamic> : [];
  }
}
