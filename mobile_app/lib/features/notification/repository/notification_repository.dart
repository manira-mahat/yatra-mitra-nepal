import '../../../services/api_service.dart';
import '../api_provider/notification_api_provider.dart';

class NotificationRepository {
  final NotificationApiProvider apiProvider;

  NotificationRepository(ApiService api)
      : apiProvider = NotificationApiProvider(api);

  Future<dynamic> load() => apiProvider.list();
  Future<void> markRead(int id) => apiProvider.markRead(id);
  Future<void> markAllRead() => apiProvider.markAllRead();
}
