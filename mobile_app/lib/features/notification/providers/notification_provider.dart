import 'package:flutter/foundation.dart';
import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/notification_repository.dart';

class NotificationProvider extends ChangeNotifier {
  final NotificationRepository? repository;
  bool _isLoading = false;

  bool get isLoading => _isLoading;
  List<Map<String, dynamic>> items = [];
  String? error;

  NotificationProvider([ApiService? api])
      : repository = api == null ? null : NotificationRepository(api);

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  Future<void> load() async {
    if (repository == null) return;
    _isLoading = true;
    notifyListeners();
    try {
      final data = await repository!.load();
      items = data is Map
          ? (data['results'] as List?)?.cast<Map<String, dynamic>>() ?? []
          : data is List
              ? data.cast<Map<String, dynamic>>()
              : [];
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to load notifications.';
    }
    _isLoading = false;
    notifyListeners();
  }

  Future<void> markRead(int id) async {
    await repository?.markRead(id);
    await load();
  }

  Future<void> markAllRead() async {
    await repository?.markAllRead();
    await load();
  }
}
