import '../../../services/api_service.dart';

class NotificationApiProvider {
  final ApiService api;

  NotificationApiProvider(this.api);

  Future<dynamic> list() async =>
      (await api.get<dynamic>('/notifications/')).data;
  Future<void> markRead(int id) =>
      api.patch('/notifications/$id/read/');
  Future<void> markAllRead() =>
      api.patch('/notifications/mark-all-read/');
}
