import 'package:flutter/foundation.dart';

import '../../../core/data/api_exception.dart';
import '../../../services/api_service.dart';
import '../repository/itinerary_repository.dart';

class ItineraryProvider extends ChangeNotifier {
  final ItineraryRepository? repository;
  bool _isLoading = false;
  String? _error;

  bool get isLoading => _isLoading;
  String? get error => _error;
  List<Map<String, dynamic>> items = [];

  ItineraryProvider([ApiService? api])
      : repository = api == null ? null : ItineraryRepository(api);

  Future<void> load() async {
    if (repository == null) return;
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final data = await repository!.load();
      if (data is Map<String, dynamic>) {
        items = (data['results'] as List?)?.cast<Map<String, dynamic>>() ?? [];
      } else if (data is List) {
        items = data.cast<Map<String, dynamic>>();
      }
    } on ApiException catch (error) {
      _error = error.message;
    } catch (_) {
      _error = 'Unable to load itineraries.';
    }
    _isLoading = false;
    notifyListeners();
  }

  Future<bool> create(Map<String, dynamic> data) async {
    if (repository == null) return false;
    _isLoading = true;
    notifyListeners();
    try {
      await repository!.create(data);
      await load();
      return true;
    } on ApiException catch (error) {
      _error = error.message;
    } catch (_) {
      _error = 'Unable to create itinerary.';
    }
    _isLoading = false;
    notifyListeners();
    return false;
  }

  Future<List<dynamic>> suggestStopOrder(
    int itineraryId,
    List<int> stopIds,
  ) async {
    if (repository == null) return [];
    final result = await repository!.suggestStopOrder(itineraryId, stopIds);
    return (result['suggested_stops'] as List?) ?? [];
  }

  void setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }
}
