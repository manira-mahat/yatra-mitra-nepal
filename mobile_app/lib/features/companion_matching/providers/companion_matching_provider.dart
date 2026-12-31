import 'package:flutter/foundation.dart';
import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/companion_matching_repository.dart';

class CompanionMatchingProvider extends ChangeNotifier {
  final CompanionMatchingRepository? repository;
  bool _isLoading = false;

  bool get isLoading => _isLoading;
  List<Map<String, dynamic>> matches = [];
  String? error;

  CompanionMatchingProvider([ApiService? api])
      : repository = api == null ? null : CompanionMatchingRepository(api);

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
      matches = await repository!.load();
    } on ApiException catch (exception) {
      error = exception.message;
    } catch (_) {
      error = 'Unable to load matching plans.';
    }
    _isLoading = false;
    notifyListeners();
  }
}
