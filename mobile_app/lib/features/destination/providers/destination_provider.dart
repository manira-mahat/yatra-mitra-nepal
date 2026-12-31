import 'package:flutter/foundation.dart';

import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/destination_repository.dart';

class DestinationProvider extends ChangeNotifier {
  DestinationRepository? repository;
  bool _isLoading = false;
  String? _error;
  List<Map<String, dynamic>> _destinations = [];
  Map<String, dynamic>? _selected;

  List<Map<String, dynamic>> get destinations => _destinations;
  Map<String, dynamic>? get selected => _selected;
  DestinationProvider([ApiService? api]) {
    if (api != null) repository = DestinationRepository(api);
  }

  Future<void> load({String? search, String? region, String? difficulty}) async {
    if (repository == null) return;
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final data = await repository!.loadDestinations(
        search: search,
        region: region,
        difficulty: difficulty,
      );
      if (data is Map<String, dynamic>) {
        final results = data['results'];
        _destinations = results is List
            ? results.cast<Map<String, dynamic>>()
            : [];
      } else if (data is List) {
        _destinations = data.cast<Map<String, dynamic>>();
      }
    } on ApiException catch (error) {
      _error = error.message;
    } catch (_) {
      _error = 'Unable to load destinations.';
    }
    _isLoading = false;
    notifyListeners();
  }

  bool get isLoading => _isLoading;
  String? get error => _error;

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  void setError(String? value) {
    _error = value;
    notifyListeners();
  }

  void setDestinations(List<Map<String, dynamic>> values) {
    _destinations = values;
    notifyListeners();
  }

  void select(Map<String, dynamic> destination) {
    _selected = destination;
    notifyListeners();
  }
}
