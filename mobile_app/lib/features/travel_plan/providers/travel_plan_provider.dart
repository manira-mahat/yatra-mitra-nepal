import 'package:flutter/foundation.dart';
import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/travel_plan_repository.dart';

class TravelPlanProvider extends ChangeNotifier {
  final TravelPlanRepository? repository;
  bool _isLoading = false;

  bool get isLoading => _isLoading;
  List<Map<String, dynamic>> items = [];
  String? error;

  TravelPlanProvider([ApiService? api])
      : repository = api == null ? null : TravelPlanRepository(api);

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  Future<void> load() async {
    if (repository == null) return;
    _isLoading = true;
    error = null;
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
      error = 'Unable to load travel plans.';
    }
    _isLoading = false;
    notifyListeners();
  }

  Future<bool> create(Map<String, dynamic> data) async {
    if (repository == null) return false;
    try {
      await repository!.create(data);
      await load();
      return true;
    } on ApiException catch (exception) {
      error = exception.message;
      notifyListeners();
      return false;
    }
  }

  Future<void> action(int id, String action) async {
    await repository?.action(id, action);
    await load();
  }
}
