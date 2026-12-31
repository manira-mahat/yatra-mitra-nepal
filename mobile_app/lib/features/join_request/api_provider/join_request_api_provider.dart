import '../../../services/api_service.dart';

class JoinRequestApiProvider {
  final ApiService api;

  JoinRequestApiProvider(this.api);

  Future<dynamic> list({required bool receivedOnly}) async =>
      (await api.get<dynamic>(
        '/join-requests/',
        queryParameters: {'direction': receivedOnly ? 'received' : 'sent'},
      )).data;

  Future<void> send(int travelPlanId, String message) =>
      api.post('/join-requests/', data: {
        'travel_plan': travelPlanId,
        'message': message,
      });

  Future<void> action(int id, String action) =>
      api.patch('/join-requests/$id/$action/');
}
