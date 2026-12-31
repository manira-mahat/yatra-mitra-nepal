import 'package:flutter/foundation.dart';

import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/join_request_repository.dart';

class JoinRequestProvider extends ChangeNotifier {
  final JoinRequestRepository repository;
  List<Map<String, dynamic>> sent = [];
  List<Map<String, dynamic>> received = [];
  bool isLoading = false;
  String? error;

  JoinRequestProvider(ApiService api)
      : repository = JoinRequestRepository(api);

  Future<void> load({bool receivedOnly = false}) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      final data = await repository.load(receivedOnly: receivedOnly);
      final items = data is Map
          ? (data['results'] as List?)?.cast<Map<String, dynamic>>() ?? []
          : data is List
              ? data.cast<Map<String, dynamic>>()
              : <Map<String, dynamic>>[];
      if (receivedOnly) {
        received = items;
      } else {
        sent = items;
      }
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to load join requests.';
    }
    isLoading = false;
    notifyListeners();
  }

  Future<bool> send(int travelPlanId, String message) async {
    try {
      await repository.send(travelPlanId, message);
      await load();
      return true;
    } on ApiException catch (exception) {
      error = exception.message;
      notifyListeners();
      return false;
    }
  }

  Future<bool> action(int id, String action) async {
    try {
      await repository.action(id, action);
      await load(receivedOnly: true);
      await load();
      return true;
    } on ApiException catch (exception) {
      error = exception.message;
      notifyListeners();
      return false;
    }
  }
}
