import '../../../services/api_service.dart';
import '../api_provider/join_request_api_provider.dart';

class JoinRequestRepository {
  final JoinRequestApiProvider apiProvider;

  JoinRequestRepository(ApiService api)
      : apiProvider = JoinRequestApiProvider(api);

  Future<dynamic> load({required bool receivedOnly}) =>
      apiProvider.list(receivedOnly: receivedOnly);
  Future<void> send(int travelPlanId, String message) =>
      apiProvider.send(travelPlanId, message);
  Future<void> action(int id, String action) =>
      apiProvider.action(id, action);
}
